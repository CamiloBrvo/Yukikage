// Small helpers of the fight: maths, clip timing (works without clips), root motion, the blade as a moving segment, segment / capsule distance.
import * as THREE from 'three';
import { FALLBACK } from '../player/player.js';
export const lerp = (a, b, k) => a + (b - a) * k;
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const rand = (a = 1, b = null) => b === null ? Math.random() * a : a + Math.random() * (b - a), yawTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z), flatDist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), fwd = y => V(Math.sin(y), 0, Math.cos(y));
/** weighted choice: [[item, weight], ...] */
export const choose = list => { let w = rand(list.reduce((s, x) => s + x[1], 0)); for (const [x, k] of list) if ((w -= k) <= 0) return x; return list.at(-1)[0]; };
const EXTRA = { e_attack1: [1.27, { swing: .57, hit_start: .63, hit_end: .76, cancel: 1 }], e_attack2: [1.4, { swing: .68, hit_start: .72, hit_end: .86, cancel: 1.12 }] };

/** the first of these clips that the character knows: new moves fall back to the first set (anims.glb) */
export const pick = (anim, ...names) => names.find(n => n && anim.has(n)) ?? names.at(-1);
/** [duration, { event: seconds }] of a clip, from the json files or the fallback table */
export function timing(anim, name) { const m = anim.meta[name], f = FALLBACK?.[name] ?? EXTRA[name] ?? [.8, {}]; return [anim.has(name) ? anim.duration(name) : m?.duration ?? f[0], { ...(f[1] ?? {}), ...Object.fromEntries((m?.events ?? []).map(e => [e.name, e.t])) }]; }
/** displacement the clip was drawn for at t seconds. col: 1 forward, 2 up, 3 yaw (degrees), 4 left */
export function rootAt(anim, name, t, col = 1) { const r = anim.meta[name]?.root; if (!r?.length) return 0; const v = q => q[col] ?? 0; if (t <= r[0][0]) return v(r[0]); for (let i = 1; i < r.length; i++) if (t <= r[i][0]) { const a = r[i - 1], b = r[i]; return v(a) + (v(b) - v(a)) * (t - a[0]) / (b[0] - a[0]); } return v(r.at(-1)); }
/** curve that travels `metres` with the rhythm of the clip */
export function lunge(anim, name, metres) { const d = timing(anim, name)[0], end = rootAt(anim, name, d); return Math.abs(end) < .05 ? k => metres * sm(.12, .5, k) : k => metres * rootAt(anim, name, k * d) / end; }
/** the clip's own motion on the ground: k -> [forward, right] */
export function glide(anim, name, kf = 1, kl = 1) { const d = timing(anim, name)[0]; return k => [rootAt(anim, name, k * d) * kf, -rootAt(anim, name, k * d, 4) * kl]; }

/** a step that keeps aiming at a body which is pushed about: during each window [from, to] (seconds of the clip) the distance to e goes to `near`. Never further than reach, nor `chase` more than it looked at the start, so that a step back still works */
export function homing(P, e, near, reach, windows, dur, from = 0, chase = .45) {
  let gone = 0, last = from; const top = Math.min(reach, Math.max(0, flatDist(e.pos, P.pos) - near) + chase);
  return k => { const t = k * dur; if (t <= last) return gone; for (const [a, b] of windows) if (t > a && last < b) { const f0 = sm(a, b, last), f = f0 >= 1 ? 1 : (sm(a, b, t) - f0) / (1 - f0); gone = Math.min(top, gone + Math.max(-.12, flatDist(e.pos, P.pos) - near) * f); } last = t; return gone; };
}

const p0 = V(), p1 = V(), s = V();
/** A sword (or a pole) as a segment from `from` metres above the grip to its highest vertex, followed from frame to frame */
export class Blade {
  constructor(node, from = .13) {
    this.node = node; this.tip = V(0, .83, 0); this.base = V(0, from, 0); this.prev = null; this.pos = V(); this.q = new THREE.Quaternion(); node.updateWorldMatrix(true, true); const inv = node.matrixWorld.clone().invert(), m = new THREE.Matrix4(), v = V(); let best = -9;
    node.traverse(o => { if (!o.isMesh) return; m.multiplyMatrices(inv, o.matrixWorld); const a = o.geometry.attributes.position; for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(m); if (v.y > best) { best = v.y; this.tip.copy(v); } } });
  }
  reset() { this.prev = null; }
  tick(n = 7) {
    this.node.matrixWorld.decompose(p1, this.q, s); const out = [], P = this.prev; if (P) { const q = new THREE.Quaternion(); const steps = Math.max(1, Math.min(n, Math.ceil(P.q.angleTo(this.q) / .09 + P.p.distanceTo(p1) / .15))); for (let i = 1; i <= steps; i++) { const k = i / steps; q.slerpQuaternions(P.q, this.q, k); p0.lerpVectors(P.p, p1, k); out.push({ a: this.base.clone().applyQuaternion(q).add(p0), b: this.tip.clone().applyQuaternion(q).add(p0), k }); } }
    this.prev = { p: p1.clone(), q: this.q.clone() }; if (!out.length) out.push({ a: this.base.clone().applyQuaternion(this.q).add(p1), b: this.tip.clone().applyQuaternion(this.q).add(p1), k: 1 }); this.last = out.at(-1); return out;
  }
}
const d1 = V(), d2 = V(), r = V();
/** closest approach of a blade segment { a, b } to the vertical axis (feet at pos, from y0 to y1): { d, point on the blade } */
export function axisDistance(g, pos, y0, y1, out) {
  d1.subVectors(g.b, g.a); d2.set(0, y1 - y0, 0); r.set(g.a.x - pos.x, g.a.y - pos.y - y0, g.a.z - pos.z); const a = d1.lengthSq(), e = d2.lengthSq(), f = d2.dot(r), c = d1.dot(r), b = d1.dot(d2), den = a * e - b * b; let u = den > 1e-7 ? clamp((b * f - c * e) / den, 0, 1) : 0, t = (b * u + f) / e; if (t < 0) { t = 0; u = clamp(-c / a, 0, 1); } else if (t > 1) { t = 1; u = clamp((b - c) / a, 0, 1); }
  out.copy(g.a).addScaledVector(d1, u); return Math.hypot(out.x - pos.x, out.y - (pos.y + y0 + (y1 - y0) * t), out.z - pos.z);
}
