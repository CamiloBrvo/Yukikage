// Small helpers shared by the modules of src/play.
import * as THREE from 'three';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, k) => a + (b - a) * k, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
export const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), yawTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z), fwd = y => V(Math.sin(y), 0, Math.cos(y)), R = (a = 1, b = 0) => b + Math.random() * (a - b), one = l => l[Math.random() * l.length | 0];
export const sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** a point given in the axes of a person: left, forward, up (metres from the feet) */
export const at = (pos, yaw, left, front, up = 0) => V(pos.x + Math.cos(yaw) * left + Math.sin(yaw) * front, pos.y + up, pos.z - Math.sin(yaw) * left + Math.cos(yaw) * front);
/** a point given in the axes of a placed object { pos, ry, s } */
export const local = (o, x, y, z) => { const c = Math.cos(o.ry), s = Math.sin(o.ry), k = o.s ?? 1; return V(o.pos.x + (c * x + s * z) * k, o.pos.y + y * k, o.pos.z + (-s * x + c * z) * k); };
/** true name of a node: the loader removes dots and adds numbers, the exporter adds .001 */
export const nameOf = o => (o.userData?.name ?? o.name).replace(/\.\d+$/, '');
export const Q = (x = 0, y = 0, z = 0, w = 1) => new THREE.Quaternion(x, y, z, w), UP = V(0, 1, 0);
/** things on a square grid, for "what is near this point" */
export class Grid {
  constructor(cell = 12) { this.c = cell; this.m = new Map(); }
  key(x, z) { return (Math.floor(x / this.c) + 4096) * 8192 + Math.floor(z / this.c) + 4096; }
  add(p, v) { const k = this.key(p.x, p.z), l = this.m.get(k); if (l) l.push(v); else this.m.set(k, [v]); return k; }
  remove(k, v) { const l = this.m.get(k), i = l ? l.indexOf(v) : -1; if (i >= 0) l.splice(i, 1); }
  /** fn(v) for all in the cells touched by a square of half side r; a true answer stops the search */
  near(p, r, fn) { const c = this.c; for (let i = Math.floor((p.x - r) / c); i <= Math.floor((p.x + r) / c); i++) for (let j = Math.floor((p.z - r) / c); j <= Math.floor((p.z + r) / c); j++) { const l = this.m.get((i + 4096) * 8192 + j + 4096); if (l) for (let q = l.length - 1; q >= 0; q--) if (fn(l[q])) return l[q]; } return null; }
}
