// Instanced pools: per-instance LOD, frustum and distance culling, dithered cross-fades (attribute aFade: 1 solid, 0..1 fading out, -1..0 fading in).
// Shadows have their own instances on layer 1 (seen by the sun only): an object outside the view still casts its shadow into it. Small things live on layer 2, which the lake mirror skips.
import * as THREE from 'three';
/** the sun as seen by the pools, written by the render system each frame */
export const SHADOW = { on: false, dir: new THREE.Vector3(0, 1, 0), center: new THREE.Vector3(), half: 70 };
const HOUSE = /^(machiya|minka|teahouse|storehouse)_/;
/** set while the lens stands in a house whose doors are all shut: nothing outside this sphere can be seen (x, y, z, radius) */
export const CLOSED = { on: false, open: false, x: 0, y: 0, z: 0, r: 0 };
/** shadow casters as bare geometries: one draw per kind of face instead of one per material. Cut-out leaves keep their own (they need their picture) */
function merged(parts) {
  const plain = new Map(), out = []; for (const p of parts) { const m = p.material; if (!p.geometry.index || m.alphaTest > 0 || m.transparent) out.push(p); else { if (!plain.has(m.side)) plain.set(m.side, []); plain.get(m.side).push(p); } }
  for (const l of plain.values()) { if (l.length < 2) { out.push(...l); continue; } let nv = 0, ni = 0; for (const p of l) { nv += p.geometry.attributes.position.count; ni += p.geometry.index.count; } const P = new Float32Array(nv * 3), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni), g = new THREE.BufferGeometry(); nv = ni = 0;
    for (const p of l) { const a = p.geometry.attributes.position, x = p.geometry.index; for (let i = 0; i < a.count; i++) { const k = (nv + i) * 3; P[k] = a.getX(i); P[k + 1] = a.getY(i); P[k + 2] = a.getZ(i); } for (let i = 0; i < x.count; i++) I[ni + i] = x.getX(i) + nv; nv += a.count; ni += x.count; }
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); out.push({ geometry: g, material: l[0].material }); }
  return out;
}
/** writes 16 numbers of b (from j) into a (from k); true when something was different */
const put16 = (a, k, b, j) => { let d = false; for (let i = 0; i < 16; i++) { const v = b[j + i]; if (a[k + i] !== v) { a[k + i] = v; d = true; } } return d; };
const CELL = 64;
const FLAT = /^(grass|fern|flower|pebbles|stepstone|tracks_|stubble)/, TREE = /^(pine|cedar|bare|maple|persimmon|plum|bamboo)/, dyn = (a, n) => new THREE.InstancedBufferAttribute(a, n).setUsage(THREE.DynamicDrawUsage), RT = new THREE.Vector3(), UP = new THREE.Vector3();
const send = (b, n) => { b.clearUpdateRanges(); b.addUpdateRange(0, n); b.needsUpdate = true; };
export class Pool {
  /** lods: [[{geometry, material}], ...] ; list: [Matrix4] ; ranges: distances where each LOD ends (the last one hides the object) */
  constructor(name, lods, mats, ranges, scene) {
    this.name = name; const n = this.n = mats.length; this.r = lods.map((_, i) => i === lods.length - 1 ? ranges.at(-1) : ranges[i]); const bx = new THREE.Box3(), sp = new THREE.Sphere();
    for (const p of lods[0]) { p.geometry.computeBoundingBox(); bx.union(p.geometry.boundingBox); } bx.getBoundingSphere(sp); this.mat = new Float32Array(n * 16); this.sph = new Float32Array(n * 4); const s = new THREE.Sphere();
    mats.forEach((m, i) => { m.toArray(this.mat, i * 16); s.copy(sp).applyMatrix4(m); this.sph.set([s.center.x, s.center.y, s.center.z, s.radius], i * 4); }); const casts = !FLAT.test(name), small = sp.radius < 1.35; this.small = small; this.tree = TREE.test(name); this.house = lods.length > 2 && HOUSE.test(name); this.noShadow = /^fa_/.test(name) ? 18 : sp.radius < .7 ? 30 : small ? 45 : 1e9; this.cells = this.grid(); const door = /^door:/.test(name);
    this.lods = lods.map((parts, li) => { const im = dyn(new Float32Array(this.mat), 16), fade = dyn(new Float32Array(n).fill(1), 1), sm = dyn(new Float32Array(casts ? n * 16 : 16), 16);
      const meshes = parts.map(p => { const g = p.geometry.clone(); g.setAttribute('aFade', fade); const o = new THREE.InstancedMesh(g, p.material, n); o.instanceMatrix = im; o.frustumCulled = false; o.castShadow = false; o.receiveShadow = true; o.name = name; o.renderOrder = p.material.alphaTest > 0 ? 3 : door || this.house ? 0 : 1; if (small && !door) o.layers.set(2); scene.add(o); return o; });
      const cast = !casts || (this.house && !li) ? [] : parts.filter(p => p.shadow !== false); const shadows = casts ? merged(cast).map(p => { const o = new THREE.InstancedMesh(p.geometry, p.material, n); o.instanceMatrix = sm; o.frustumCulled = false; o.castShadow = true; o.receiveShadow = false; o.layers.set(1); o.name = name + '#shadow'; o.count = 0; o.visible = false; scene.add(o); return o; }) : []; return { meshes, im, fade, count: 0, shadows, sm, sc: 0, dm: true, df: true, ds: true }; });
  }
  /** the instances sorted into squares of the world, so that whole squares are skipped at once: [indices, x, y, z, radius] */
  grid() {
    if (this.n < 6) return null; const m = new Map(), S = this.sph; for (let i = 0; i < this.n; i++) { const k = Math.floor(S[i * 4] / CELL) * 4096 + Math.floor(S[i * 4 + 2] / CELL); if (!m.has(k)) m.set(k, []); m.get(k).push(i); }
    return [...m.values()].map(l => { const b = new THREE.Box3(), v = new THREE.Vector3(), c = new THREE.Vector3(); for (const i of l) b.expandByPoint(v.fromArray(S, i * 4)); b.getCenter(c); let r = 0; for (const i of l) r = Math.max(r, c.distanceTo(v.fromArray(S, i * 4)) + S[i * 4 + 3]); return [l, c.x, c.y, c.z, r + 2]; });      // 2 m of play: doors slide, props are knocked about
  }
  /** near instances first: what they hide is then never shaded. Again only when the lens has moved */
  sort(c) {
    if (this.sc && Math.hypot(c.x - this.sc.x, c.y - this.sc.y, c.z - this.sc.z) < 2.5) return; (this.sc ??= new THREE.Vector3()).copy(c); const S = this.sph, D = this.dist ??= new Float32Array(this.n); for (const q of this.cells) q[5] = Math.hypot(q[1] - c.x, q[2] - c.y, q[3] - c.z); this.cells.sort((a, b) => a[5] - b[5]);
    for (const q of this.cells) { if (q[5] - q[4] > 120) continue; for (const i of q[0]) D[i] = (S[i * 4] - c.x) ** 2 + (S[i * 4 + 1] - c.y) ** 2 + (S[i * 4 + 2] - c.z) ** 2; q[0].sort((a, b) => D[a] - D[b]); }
  }
  push(l, i, f) { const L = this.lods[l], k = L.count++; if (put16(L.im.array, k * 16, this.mat, i * 16)) L.dm = true; if (L.fade.array[k] !== f) { L.fade.array[k] = f; L.df = true; } }
  /** every instance at one LOD (top-down map of the world) */
  fill(l) { for (const L of this.lods) L.count = 0; for (let i = 0; i < this.n; i++) this.push(l, i, 1); this.flush(); }
  flush() { for (const L of this.lods) { for (const m of L.meshes) { m.count = L.count; m.visible = L.count > 0; } if (!L.count) continue; if (L.dm) send(L.im, L.count * 16); if (L.df) send(L.fade, L.count); L.dm = L.df = false; } }
  update(c, P, k) {
    for (const L of this.lods) { L.count = 0; L.sc = 0; } const S = this.sph, last = this.lods.length - 1, sh = SHADOW.on && this.lods.some(L => L.shadows.length), D = SHADOW.dir, C = SHADOW.center, H = SHADOW.half;
    const one = i => { const j = i * 4, x = S[j], y = S[j + 1], z = S[j + 2], r = S[j + 3], d = Math.max(0, Math.hypot(x - c.x, y - c.y, z - c.z) - r), far = this.r[last] * (this.r[last] > 1e8 ? 1 : k); if (d > far) return; const shut = CLOSED.on ? Math.hypot(x - CLOSED.x, y - CLOSED.y, z - CLOSED.z) - CLOSED.r - r : -1; if (shut > (this.small ? 0 : 35)) return;       // shut in: only big things near the house still throw their shadow on it
      let l = 0; while (l < last && d > this.r[l] * k) l++;
      if (sh && d < this.noShadow) { const dx = x - C.x, dy = y - C.y, dz = z - C.z; if (Math.abs(dx * RT.x + dy * RT.y + dz * RT.z) < H + r && Math.abs(dx * UP.x + dy * UP.y + dz * UP.z) < H + r) { // in the shadow box, and its shadow (the sphere swept away from the light) may touch the view
          const T = Math.min(90, (y + r - C.y + 14) / Math.max(D.y, .1)); let out = false; for (let q = 0; q < 24 && !out; q += 4) { const a = P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3], b = a - (P[q] * D.x + P[q + 1] * D.y + P[q + 2] * D.z) * T; out = a < -r && b < -r; }
          if (!out) { const L = this.lods[this.house ? Math.max(1, l) : d > (this.tree ? 9 : 16) ? Math.min(last, l + 1) : l]      // houses: the middle model casts, same outline at a third of the cost
         ; if (put16(L.sm.array, L.sc++ * 16, this.mat, i * 16)) L.ds = true; } } }
      let out = false; for (let q = 0; q < 24 && !out; q += 4) out = P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3] < -r; if (out || shut > 0) return;
      const lim = this.r[l] * k, w = lim * .08, t = (lim - d) / w; if (l === last) this.push(l, i, far > 1e8 ? 1 : Math.min(1, (far - d) / (far * .06))); else if (t >= 1) this.push(l, i, 1); else { this.push(l, i, t); this.push(l + 1, i, -t); } };
    if (this.cells) this.sort(c); if (!this.cells) for (let i = 0; i < this.n; i++) one(i); else { const last1 = this.r[last] > 1e8 ? 1e9 : this.r[last] * k; for (const [l, x, y, z, r] of this.cells) {
      if (Math.hypot(x - c.x, y - c.y, z - c.z) - r > last1 || (CLOSED.on && Math.hypot(x - CLOSED.x, y - CLOSED.y, z - CLOSED.z) > CLOSED.r + r + 35)) continue; let out = false; for (let q = 0; q < 24 && !out; q += 4) out = P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3] < -r;
      if (out) { if (!sh) continue; const dx = x - C.x, dy = y - C.y, dz = z - C.z; if (Math.abs(dx * RT.x + dy * RT.y + dz * RT.z) > H + r || Math.abs(dx * UP.x + dy * UP.y + dz * UP.z) > H + r) continue; } for (let i = 0; i < l.length; i++) one(l[i]); } }
    this.flush(); for (const L of this.lods) if (L.shadows.length) { for (const m of L.shadows) { m.count = L.sc; m.visible = L.sc > 0; } if (L.sc && L.ds) { send(L.sm, L.sc * 16); L.ds = false; } }
  }
}
const F = new THREE.Frustum(), M = new THREE.Matrix4(), PL = new Float32Array(24);
export function cullPools(pools, cam, k) { RT.set(0, 1, 0).cross(SHADOW.dir).normalize(); UP.copy(SHADOW.dir).cross(RT); cam.updateMatrixWorld(); F.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); F.planes.forEach((p, i) => PL.set([p.normal.x, p.normal.y, p.normal.z, p.constant], i * 4)); for (const p of pools) p.update(cam.position, PL, k); }
