// Instanced pools: per-instance LOD, frustum and distance culling, dithered cross-fades (attribute aFade: 1 solid, 0..1 fading out, -1..0 fading in).
// Shadows have their own instances on layer 1 (seen by the sun only): an object outside the view still casts its shadow into it. Small things live on layer 2, which the lake mirror skips.
import * as THREE from 'three';
/** the sun as seen by the pools, written by the render system each frame */
export const SHADOW = { on: false, dir: new THREE.Vector3(0, 1, 0), center: new THREE.Vector3(), half: 70 };
const FLAT = /^(grass|fern|flower|pebbles|stepstone)/, TREE = /^(pine|cedar|bare|maple|persimmon|plum|bamboo)/, dyn = (a, n) => new THREE.InstancedBufferAttribute(a, n).setUsage(THREE.DynamicDrawUsage), RT = new THREE.Vector3(), UP = new THREE.Vector3();
export class Pool {
  /** lods: [[{geometry, material}], ...] ; list: [Matrix4] ; ranges: distances where each LOD ends (the last one hides the object) */
  constructor(name, lods, mats, ranges, scene) {
    this.name = name; const n = this.n = mats.length; this.r = lods.map((_, i) => i === lods.length - 1 ? ranges.at(-1) : ranges[i]); const bx = new THREE.Box3(), sp = new THREE.Sphere();
    for (const p of lods[0]) { p.geometry.computeBoundingBox(); bx.union(p.geometry.boundingBox); } bx.getBoundingSphere(sp); this.mat = new Float32Array(n * 16); this.sph = new Float32Array(n * 4); const s = new THREE.Sphere();
    mats.forEach((m, i) => { m.toArray(this.mat, i * 16); s.copy(sp).applyMatrix4(m); this.sph.set([s.center.x, s.center.y, s.center.z, s.radius], i * 4); }); const casts = !FLAT.test(name), small = sp.radius < 1.35; this.tree = TREE.test(name);
    this.lods = lods.map(parts => { const im = dyn(new Float32Array(this.mat), 16), fade = dyn(new Float32Array(n).fill(1), 1), sm = dyn(new Float32Array(casts ? n * 16 : 16), 16);
      const meshes = parts.map(p => { const g = p.geometry.clone(); g.setAttribute('aFade', fade); const o = new THREE.InstancedMesh(g, p.material, n); o.instanceMatrix = im; o.frustumCulled = false; o.castShadow = false; o.receiveShadow = true; o.name = name; if (small) o.layers.set(2); scene.add(o); return o; });
      const shadows = casts ? parts.filter(p => p.shadow !== false).map(p => { const o = new THREE.InstancedMesh(p.geometry, p.material, n); o.instanceMatrix = sm; o.frustumCulled = false; o.castShadow = true; o.receiveShadow = false; o.layers.set(1); o.name = name + '#shadow'; o.count = 0; o.visible = false; scene.add(o); return o; }) : []; return { meshes, im, fade, count: 0, shadows, sm, sc: 0 }; });
  }
  push(l, i, f) { const L = this.lods[l], k = L.count++; L.im.array.set(this.mat.subarray(i * 16, i * 16 + 16), k * 16); L.fade.array[k] = f; }
  /** every instance at one LOD (top-down map of the world) */
  fill(l) { for (const L of this.lods) L.count = 0; for (let i = 0; i < this.n; i++) this.push(l, i, 1); this.flush(); }
  flush() { for (const L of this.lods) { for (const m of L.meshes) { m.count = L.count; m.visible = L.count > 0; } for (const [b, s] of [[L.im, 16], [L.fade, 1]]) { b.clearUpdateRanges(); if (L.count) { b.addUpdateRange(0, L.count * s); b.needsUpdate = true; } } } }
  update(c, P, k) {
    for (const L of this.lods) { L.count = 0; L.sc = 0; } const S = this.sph, last = this.lods.length - 1, sh = SHADOW.on && this.lods[0].shadows.length > 0, D = SHADOW.dir, C = SHADOW.center, H = SHADOW.half;
    for (let i = 0; i < this.n; i++) { const j = i * 4, x = S[j], y = S[j + 1], z = S[j + 2], r = S[j + 3], d = Math.max(0, Math.hypot(x - c.x, y - c.y, z - c.z) - r), far = this.r[last] * (this.r[last] > 1e8 ? 1 : k); if (d > far) continue;
      let l = 0; while (l < last && d > this.r[l] * k) l++;
      if (sh) { const dx = x - C.x, dy = y - C.y, dz = z - C.z; if (Math.abs(dx * RT.x + dy * RT.y + dz * RT.z) < H + r && Math.abs(dx * UP.x + dy * UP.y + dz * UP.z) < H + r) { // in the shadow box, and its shadow (the sphere swept away from the light) may touch the view
          const T = Math.min(90, (y + r - C.y + 14) / Math.max(D.y, .1)); let out = false; for (let q = 0; q < 24 && !out; q += 4) { const a = P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3], b = a - (P[q] * D.x + P[q + 1] * D.y + P[q + 2] * D.z) * T; out = a < -r && b < -r; }
          if (!out) { const L = this.lods[d > (this.tree ? 9 : 16) ? Math.min(last, l + 1) : l]; L.sm.array.set(this.mat.subarray(i * 16, i * 16 + 16), L.sc++ * 16); } } }
      let out = false; for (let q = 0; q < 24 && !out; q += 4) out = P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3] < -r; if (out) continue;
      const lim = this.r[l] * k, w = lim * .08, t = (lim - d) / w; if (l === last) this.push(l, i, far > 1e8 ? 1 : Math.min(1, (far - d) / (far * .06))); else if (t >= 1) this.push(l, i, 1); else { this.push(l, i, t); this.push(l + 1, i, -t); } }
    this.flush(); for (const L of this.lods) if (L.shadows.length) { for (const m of L.shadows) { m.count = L.sc; m.visible = L.sc > 0; } L.sm.clearUpdateRanges(); if (L.sc) { L.sm.addUpdateRange(0, L.sc * 16); L.sm.needsUpdate = true; } }
  }
}
const F = new THREE.Frustum(), M = new THREE.Matrix4(), PL = new Float32Array(24);
export function cullPools(pools, cam, k) { RT.set(0, 1, 0).cross(SHADOW.dir).normalize(); UP.copy(SHADOW.dir).cross(RT); cam.updateMatrixWorld(); F.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); F.planes.forEach((p, i) => PL.set([p.normal.x, p.normal.y, p.normal.z, p.constant], i * 4)); for (const p of pools) p.update(cam.position, PL, k); }
