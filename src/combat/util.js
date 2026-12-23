// Small helpers of the fight: maths, clip timing (works without clips), the blade as a moving segment, segment / capsule distance.
import * as THREE from 'three';
import { FALLBACK } from '../player/player.js';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const rand = (a = 1, b = null) => b === null ? Math.random() * a : a + Math.random() * (b - a), yawTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z), flatDist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), fwd = y => V(Math.sin(y), 0, Math.cos(y));
const EXTRA = { e_attack1: [1.27, { swing: .57, hit_start: .63, hit_end: .76, cancel: 1 }], e_attack2: [1.4, { swing: .68, hit_start: .72, hit_end: .86, cancel: 1.12 }] };

/** [duration, { event: seconds }] of a clip, from anims.json or the fallback table */
export function timing(anim, name) { const m = anim.meta[name], f = FALLBACK?.[name] ?? EXTRA[name] ?? [.8, {}]; return [anim.has(name) ? anim.duration(name) : m?.duration ?? f[0], { ...(f[1] ?? {}), ...Object.fromEntries((m?.events ?? []).map(e => [e.name, e.t])) }]; }
/** metres forward the clip was drawn for at t seconds */
export function rootAt(anim, name, t) { const r = anim.meta[name]?.root; if (!r) return 0; if (t <= r[0][0]) return r[0][1]; for (let i = 1; i < r.length; i++) if (t <= r[i][0]) { const a = r[i - 1], b = r[i]; return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]); } return r.at(-1)[1]; }
/** curve that travels `metres` with the rhythm of the clip */
export function lunge(anim, name, metres) { const d = timing(anim, name)[0], end = rootAt(anim, name, d); return Math.abs(end) < .05 ? k => metres * sm(.12, .5, k) : k => metres * rootAt(anim, name, k * d) / end; }

const p0 = V(), p1 = V(), s = V();
/** The cutting part of a weapon. tick() returns the positions it went through since the last call, interpolated along the arc of the hand. */
export class Blade {
  constructor(node) {
    this.node = node; this.tip = V(0, .83, 0); this.base = V(0, .13, 0); this.prev = null; this.pos = V(); this.q = new THREE.Quaternion(); node.updateWorldMatrix(true, true); const inv = node.matrixWorld.clone().invert(), m = new THREE.Matrix4(), v = V(); let best = -9;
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
