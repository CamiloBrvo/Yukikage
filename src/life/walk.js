// Moving on foot for villagers and cats: a small A* over the colliders, spread over several frames, and a walker that follows its path.
import * as THREE from 'three';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), yawTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z), rand = (a = 0, b = 1) => a + Math.random() * (b - a);
export const { clamp, damp } = THREE.MathUtils, choose = a => a[Math.random() * a.length | 0];
const q = V(), STEP = .45, DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];

/** height of the floor under (x, z) near y, or null when a body of radius r cannot stand there */
export function stand(W, x, z, y, r = .27, h = 1.4, step = .5) {
  const g = W.col.ground(x, y, z, step, step + .12); if (!g || g.normal.y < .6 || g.point.y < W.water + .12) return null; q.set(x, g.point.y + .32, z); W.col.capsule(q, r, h - .32); return Math.hypot(q.x - x, q.z - z) > .06 ? null : g.point.y;
}
/** the walk from a to (x, z) is open all the way: its height at the end, or null */
export function open(W, a, x, z, r = .25, h = 1.45) { const l = Math.hypot(x - a.x, z - a.z), n = Math.max(1, Math.ceil(l / .2)); let y = a.y; for (let k = 1; k <= n; k++) { const q = stand(W, a.x + (x - a.x) * k / n, a.z + (z - a.z) * k / n, y, r, h, .5); if (q === null || Math.abs(q - y) > .5) return null; y = q; } return y; }
/** the closest place to p where one can stand, p itself if it is one */
export function footing(W, p, r = .24, h = 1.4, far = 1.8) { for (let d = 0; d <= far; d += .3) for (let k = 0; k < (d ? 12 : 1); k++) { const a = k * .5236, x = p.x + Math.sin(a) * d, z = p.z + Math.cos(a) * d, y = stand(W, x, z, p.y, r, h, .7); if (y !== null && Math.abs(y - p.y) < .9) return V(x, y, z); } return null; }
/** generator: yields while searching, returns [Vector3] or null. near: distance to the goal that is enough */
export function* search(W, from, to, { near = .5, max = 3200, r, h } = {}) {
  const key = (i, j) => i + ',' + j, seen = new Map(), mids = new Map(), open = [], H = (i, j) => Math.hypot(from.x + i * STEP - to.x, from.z + j * STEP - to.z), add = n => { let k = open.length; open.push(n); while (k) { const p = k - 1 >> 1; if (open[p].f <= n.f) break; open[k] = open[p]; k = p; } open[k] = n; };
  const pop = () => { const top = open[0], n = open.pop(); if (open.length) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= open.length) break; if (c + 1 < open.length && open[c + 1].f < open[c].f) c++; if (open[c].f >= n.f) break; open[k] = open[c]; k = c; } open[k] = n; } return top; };
  const s = { i: 0, j: 0, y: from.y, g: 0, f: H(0, 0), from: null }; seen.set('0,0', s); add(s); let n = 0;
  while (open.length && n < max) {
    const c = pop(); if (c.done) continue; c.done = true; if (H(c.i, c.j) < near && Math.abs(c.y - to.y) < .8) { const out = []; for (let k = c; k; k = k.from) out.push(V(from.x + k.i * STEP, k.y, from.z + k.j * STEP)); out.reverse(); out.push(to.clone()); return smooth(W, out); }
    for (const [a, b] of DIRS) { const i = c.i + a, j = c.j + b, k = key(i, j); let o = seen.get(k); if (o?.done || o === null) continue; if (++n % 24 === 0) yield; if (!o) { const y = stand(W, from.x + i * STEP, from.z + j * STEP, c.y, r, h); if (y === null) { seen.set(k, null); continue; } o = { i, j, y, g: 1e9 }; seen.set(k, o); }
      if (Math.abs(o.y - c.y) > .48) continue; const g0 = c.g + STEP; if (g0 >= o.g) continue; const mk = c.i + i + '/' + (c.j + j); let m = mids.get(mk); if (m === undefined) mids.set(mk, m = stand(W, from.x + (c.i + i) / 2 * STEP, from.z + (c.j + j) / 2 * STEP, Math.max(c.y, o.y), r, h, .6) !== null); if (!m) continue;          // a thin wall between two free cells
      const g = c.g + Math.hypot(a, b) * STEP * (1.35 - .35 * W.sample(from.x + i * STEP, from.z + j * STEP, 1)); if (g < o.g) { o.g = g; o.f = g + H(i, j) * 1.15; o.from = c; add(o); } }
  } return null;
}
/** drops the points that a straight walk does not need */
function smooth(W, P) {
  const ok = (a, b) => { const l = flat(a, b), n = Math.ceil(l / .4); if (l > 6) return false; let y = a.y; for (let k = 1; k < n; k++) { const t = k / n; y = stand(W, a.x + (b.x - a.x) * t, a.z + (b.z - a.z) * t, y); if (y === null) return false; } return Math.abs(y - b.y) < .5; };
  const out = [P[0]]; let i = 0; while (i < P.length - 1) { let j = i + 1; for (const k of [2, 4, 8, 14]) if (i + k < P.length && ok(P[i], P[i + k])) j = i + k; else break; out.push(P[j]); i = j; } return out;
}

/** a body on the ground: position, heading, path */
export class Walker {
  constructor(G, pos, yaw, { r = .27, h = 1.4, turn = 5 } = {}) { Object.assign(this, { G, W: G.world, pos, yaw, r, h, turn, speed: 0, path: null, job: null, stuck: 0, want: yaw }); this.floor(1, true); }
  floor(dt, snap = false) { const g = this.W.col.ground(this.pos.x, this.pos.y, this.pos.z, .6, snap ? 2 : .9), y = g?.point.y ?? this.W.height(this.pos.x, this.pos.z); this.pos.y = snap ? y : damp(this.pos.y, y, 14, dt); }
  /** goes to a point; done(ok) is called at the end */
  go(to, done, o = {}) { this.stop(); this.done = done; this.job = search(this.W, this.pos.clone(), to, { r: this.r, h: this.h, ...o }); }
  /** follows points without searching */
  follow(P, done, free = false) { this.stop(); this.path = P.slice(); this.done = done; this.free = free; }
  stop() { this.path = this.job = null; this.free = false; this.done = null; this.stuck = 0; }
  /** left: how many points were still to walk, for the one who gave the path */
  end(ok) { const d = this.done; this.left = this.path?.length ?? 0; this.why = this.path ? 'blocked' : 'no way'; this.stop(); d?.(ok); }
  get moving() { return !!this.path; }
  update(dt, v) {
    if (this.job) { for (let k = this.quota?.() ?? 3; k > 0 && this.job; k--) { const r = this.job.next(); if (r.done) { this.job = null; if (r.value) this.path = r.value.slice(1); else return this.end(false); } } }
    let go = 0; if (this.path) {
      const p = this.path[0], d = flat(p, this.pos), last = this.path.length === 1; if (d < (last ? .12 : .35)) { this.path.shift(); if (!this.path.length) { this.speed = 0; return this.end(true); } }
      else { this.want = yawTo(this.pos, p); const off = Math.abs(wrap(this.want - this.yaw)); go = off > 1.2 ? 0 : v * (1 - .5 * off) * (last ? clamp(d / .5, .35, 1) : 1); }
    }
    this.speed = damp(this.speed, go, 7, dt); this.yaw += wrap(this.want - this.yaw) * (1 - Math.exp(-this.turn * dt)); if (this.speed < .02) { this.speed = 0; return; }
    const m = Math.min(this.speed * dt, this.path?.length ? flat(this.path[0], this.pos) + .02 : 9), x = this.pos.x, z = this.pos.z, a = this.path && this.speed > .3 ? this.want : this.yaw; this.pos.x += Math.sin(a) * m; this.pos.z += Math.cos(a) * m;
    if (!this.free) { q.copy(this.pos); q.y += .34; this.W.col.capsule(q, this.r * .85, this.h - .34); this.pos.x = q.x; this.pos.z = q.z; } this.floor(dt); this.stuck = go && Math.hypot(this.pos.x - x, this.pos.z - z) < m * .3 ? this.stuck + dt : 0; if (this.stuck > .4 && this.path?.length === 1 && flat(this.path[0], this.pos) < .4) return this.end(true); if (this.stuck > 1.5) this.end(false);
  }
}
