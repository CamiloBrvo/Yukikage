// The roads of the valley as a graph: the paths of public/layout.json, tied together where they meet or end near each other. Everybody finds his way with it, near or far.
// roads.way(a, b) -> [{ x, y, z, w (path width there), open (no path under the feet: near the hero the walker searches his way) }] or null
import { flat, open } from './walk.js';
const CELL = 24, JOIN = 38;
/** ways that the layout does not list: the stairs under the small torii, the steps of the pagoda, the castle, the squares of the new places */
const MORE = [
  [[88.3, -79.6], [98, -90], [107, -99.5], [119, -112.3], [130, -124], [135, -131], [133, -143]],
  [[0, 145], [0, 151], [0, 157], [0, 163], [0, 170]], [[0, 170], [-10, 174], [-20, 172]], [[0, 170], [12, 172], [29, 172]],
  [[0, 33], [0, 40], [-8, 44], [-12, 46]], [[0, 40], [8, 43.4]],
  [[302, 92], [310, 92], [310, 106]], [[280, 90], [290, 92], [302, 92]], [[315.5, 90], [325, 90], [334, 88], [334, 75]], [[310, 92], [315.5, 90]],
  [[-270, 129], [-270, 118], [-284, 112], [-300, 110], [-300, 100], [-300, 92], [-300, 79], [-291, 73.5], [-290.5, 58], [-290.5, 46.5], [-300, 45.8], [-300, 41], [-298, 28]], [[-300, 79], [-306, 72.5], [-306, 69.5]],
  [[262, 234], [256, 243], [248, 250], [241, 255]], [[256, 243], [264, 256]], [[184, -254], [196, -252], [206, -248], [214, -243]], [[180, -234], [184, -243], [184, -254]],
  [[284, -122], [290, -117], [297, -111]], [[-223, -82], [-230, -74], [-234, -70]], [[-240, -84], [-234, -74], [-246, -66]], [[-206, -174], [-198, -182], [-188, -190]], [[88.3, -60], [78, -60], [72, -60]] ];
export class Roads {
  constructor(W, floor = null) {
    this.W = W; this.floor = floor; this.N = []; this.grid = new Map(); const L = W.layout; [...(L.paths ?? []), ...MORE].forEach((p, i) => { let last = -1; const l = []; for (const [x, z] of p) { if (Math.abs(x) > W.S / 2 - 4 || Math.abs(z) > W.S / 2 - 4) { last = -1; continue; } const n = this.add(x, z, i); l.push(n); if (last >= 0) this.tie(last, n, i >= (L.paths?.length ?? 0) && flat(this.N[last], this.N[n]) > 5); last = n; } if (i >= (L.paths?.length ?? 0)) this.climb(l); });
    const N = this.N, ends = N.filter(n => n.e.length < 2); for (const n of N) this.near(n, 3.2, m => { if (m.p !== n.p && !n.e.some(e => e[0] === m.i)) this.tie(n.i, m.i); });       // crossings
    const f = N.map((_, i) => i), root = a => { while (f[a] !== a) a = f[a] = f[f[a]]; return a; }; for (const n of N) for (const e of n.e) f[root(n.i)] = root(e[0]);
    for (const n of ends) { let b = null, bd = 13; this.near(n, 13, (m, d) => { if (m.p !== n.p && d < bd) { bd = d; b = m; } }); if (b && !n.e.some(e => e[0] === b.i)) { this.tie(n.i, b.i, true); f[root(n.i)] = root(b.i); } }          // an end that stops just before another path
    for (let k = 0; k < 40; k++) { let b = null, bd = JOIN; const main = this.biggest(root); for (const n of ends) this.near(n, bd, (m, d) => { if (d < bd && root(m.i) !== root(n.i)) { bd = d; b = [n, m]; } }); if (!b) break; this.tie(b[0].i, b[1].i, true); f[root(b[0].i)] = root(b[1].i); }   // islands
    const main = this.biggest(root); this.lost = N.filter(n => root(n.i) !== main).length; for (const n of N) n.main = root(n.i) === main; this.memo = new Map();
  }
  /** the ways of MORE lead over stairs and terraces that the terrain does not know: their heights come from the feet */
  climb(l) { const N = this.N; for (let i = 1; i < l.length; i++) { const a = N[l[i - 1]], b = N[l[i]], n = Math.max(1, Math.ceil(flat(a, b) / .35)); let y = a.y; for (let k = 1; k <= n && y !== null; k++) y = this.W.col.ground(a.x + (b.x - a.x) * k / n, y, a.z + (b.z - a.z) * k / n, .6, .9)?.point.y ?? null; if (y !== null) b.y = y; } }
  biggest(root) { const c = new Map(); let b = 0, bn = 0; for (const n of this.N) { const r = root(n.i), k = (c.get(r) ?? 0) + 1; c.set(r, k); if (k > bn) { bn = k; b = r; } } return b; }
  add(x, z, p) { const n = { i: this.N.length, x, z, y: this.floor?.(x, z) ?? this.W.height(x, z), p, e: [], w: this.W.sample(x, z, 1) }, k = `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`; this.N.push(n); (this.grid.get(k) ?? this.grid.set(k, []).get(k)).push(n); return n.i; }
  tie(a, b, open = false) { const A = this.N[a], B = this.N[b], d = Math.hypot(A.x - B.x, A.z - B.z), up = Math.abs(A.y - B.y), c = d * (open ? 1.6 : 1) + up * 2; A.e.push([b, c, open]); B.e.push([a, c, open]); }
  near(p, r, f) { for (let i = Math.floor((p.x - r) / CELL); i <= Math.floor((p.x + r) / CELL); i++) for (let j = Math.floor((p.z - r) / CELL); j <= Math.floor((p.z + r) / CELL); j++) for (const n of this.grid.get(i + ',' + j) ?? []) { const d = Math.hypot(n.x - p.x, n.z - p.z); if (d < r) f(n, d); } }
  /** the closest point of the net, a little further if it is much more level */
  close(p) { let b = null, bd = 1e9; for (const r of [18, 45, 110]) { this.near(p, r, (n, d) => { if (!n.main) return; const s = d + Math.abs(n.y - p.y) * 1.5; if (s < bd) { bd = s; b = n; } }); if (b) return b; } return null; }
  /** a stretch of the net without anything in the way: height at its end, or null. Each one is walked over once, with the colliders of the present layout */
  lane(a, x, z) { const M = this.lanes ??= new Map(), k = `${a.x.toFixed(1)},${a.z.toFixed(1)},${x.toFixed(1)},${z.toFixed(1)}`; let y = M.get(k); if (y === undefined) { if (M.size > 6000) M.clear(); M.set(k, y = open(this.W, a, x, z)); } return y; }
  /** a long walk over named paths of the layout (or points [x, z]): { P: [{ x, z, d }], stops: [d], length, loop } with d = metres from the start */
  tour(names) {
    const L = this.W.layout, id = n => L.pathNames.indexOf(n), legs = names.map(n => Array.isArray(n) ? [n] : n === 'stairs_torii' ? MORE[0] : L.paths[id(n)]).filter(Boolean).map(l => l.slice()), D = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]); if (!legs.length) return null;
    if (legs[1]) { const [a, b] = legs, e = q => Math.min(...b.map(p => D(p, q))); if (e(a[0]) < e(a.at(-1))) a.reverse(); } const P = [], stops = [0]; let d = 0, last = null; const add = q => { if (last) d += D(last, q); last = q; let y = null; this.near({ x: q[0], z: q[1] }, 2.5, (n, r) => { if (y === null || r < y[1]) y = [n.y, r]; }); P.push({ x: q[0], z: q[1], y: y?.[0] ?? this.floor?.(q[0], q[1]) ?? this.W.height(q[0], q[1]), d }); };
    for (const l of legs) { if (last && D(l[0], last) > D(l.at(-1), last)) l.reverse(); if (last && l.length > 6) { let k = 0; l.forEach((q, i) => { if (D(q, last) < D(l[k], last) - .5) k = i; }); if (k < l.length * .6) l.splice(0, k); } const d0 = d; for (const q of l) add(q); const m = d - d0; if (m > 130) stops.push(d0 + m / 2); if (m > 20 || l.length === 1) stops.push(d); }
    return { P, stops, length: d, loop: D(legs[0][0], last) < 60 };
  }
  way(a, b) {
    const A = this.close(a), B = this.close(b); if (!A || !B) return null; const id = A.i * 4096 + B.i; let m = this.memo.get(id); if (!m) { m = this.solve(A, B); if (this.memo.size > 900) this.memo.clear(); this.memo.set(id, m); } return m;
  }
  solve(A, B) {
    const N = this.N, g = new Map([[A.i, 0]]), from = new Map(), done = new Set(), heap = [[0, A.i]], push = e => { let k = heap.length; heap.push(e); while (k) { const p = k - 1 >> 1; if (heap[p][0] <= e[0]) break; heap[k] = heap[p]; k = p; } heap[k] = e; };
    const pop = () => { const top = heap[0], e = heap.pop(); if (heap.length) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[c][0] >= e[0]) break; heap[k] = heap[c]; k = c; } heap[k] = e; } return top[1]; };
    while (heap.length) { const i = pop(); if (done.has(i)) continue; done.add(i); if (i === B.i) break; const n = N[i]; for (const [j, c, open] of n.e) { if (done.has(j)) continue; const s = g.get(i) + c; if (s < (g.get(j) ?? 1e9)) { g.set(j, s); from.set(j, [i, open]); push([s + Math.hypot(N[j].x - B.x, N[j].z - B.z), j]); } } }
    if (!done.has(B.i)) return null; const out = []; for (let i = B.i; i !== undefined;) { const q = from.get(i), n = N[i]; out.push({ x: n.x, y: n.y, z: n.z, w: n.w, open: q?.[1] ?? false }); i = q?.[0]; } return out.reverse();
  }
}
