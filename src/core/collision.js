// Static and moving mesh colliders (one BVH per shape, shared by its copies) in a hash grid, plus the terrain height field.
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const CELL = 12, key = (i, j) => (i + 4096) * 8192 + j + 4096;
const lean = g => { const o = new THREE.BufferGeometry(), p = g.attributes.position, a = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { a[i * 3] = p.getX(i); a[i * 3 + 1] = p.getY(i); a[i * 3 + 2] = p.getZ(i); } o.setAttribute('position', new THREE.BufferAttribute(a, 3)); o.setIndex(g.index ? Array.from(g.index.array) : [...Array(p.count).keys()]); return o; };
const V = () => new THREE.Vector3(), v1 = V(), v2 = V(), v3 = V(), v4 = V(), seg = new THREE.Line3(), wseg = new THREE.Line3(), box = new THREE.Box3(), ray = new THREE.Ray(), P1 = V(), P2 = V();

export class Collision {
  /** height(x,z) -> y of the ground */
  constructor(height = () => 0) { this.height = height; this.grid = new Map(); this.items = new Set(); this.stamp = 0; }
  static shape(geos) { const g = geos.length > 1 ? mergeGeometries(geos.map(lean)) : lean(geos[0]); g.computeBoundingBox(); return { g, bvh: new MeshBVH(g, { maxLeafSize: 6 }) }; }
  /** matrix must have a uniform scale. meta: { kind, ref, climb = true, oneSided } is readable on every hit as hit.item */
  add(shape, matrix, meta = {}) { const it = { shape, climb: true, enabled: true, ...meta, m: matrix.clone(), inv: new THREE.Matrix4(), q: new THREE.Quaternion(), qi: new THREE.Quaternion(), s: 1, box: new THREE.Box3(), cells: [], stamp: 0 }; this.items.add(it); this.place(it); return it; }
  /** moves a collider (doors, carts) */
  move(it, matrix) { it.m.copy(matrix); for (const k of it.cells) { const c = this.grid.get(k), i = c.indexOf(it); if (i >= 0) c.splice(i, 1); } it.cells.length = 0; this.place(it); }
  remove(it) { for (const k of it.cells) { const c = this.grid.get(k), i = c.indexOf(it); if (i >= 0) c.splice(i, 1); } this.items.delete(it); }
  place(it) {
    it.inv.copy(it.m).invert(); it.m.decompose(v1, it.q, v2); it.s = v2.x; it.qi.copy(it.q).invert(); it.box.copy(it.shape.g.boundingBox).applyMatrix4(it.m); const b = it.box;
    for (let i = Math.floor(b.min.x / CELL); i <= Math.floor(b.max.x / CELL); i++) for (let j = Math.floor(b.min.z / CELL); j <= Math.floor(b.max.z / CELL); j++) { const k = key(i, j); (this.grid.get(k) ?? this.grid.set(k, []).get(k)).push(it); it.cells.push(k); }
  }
  near(b, out = []) { out.length = 0; const st = ++this.stamp; for (let i = Math.floor(b.min.x / CELL); i <= Math.floor(b.max.x / CELL); i++) for (let j = Math.floor(b.min.z / CELL); j <= Math.floor(b.max.z / CELL); j++) for (const it of this.grid.get(key(i, j)) ?? []) if (it.stamp !== st) { it.stamp = st; if (it.enabled && it.box.intersectsBox(b)) out.push(it); } return out; }
  normal(x, z, out = V()) { const e = .35; return out.set(this.height(x - e, z) - this.height(x + e, z), 2 * e, this.height(x, z - e) - this.height(x, z + e)).normalize(); }

  /** first hit along a unit direction: { point, normal (facing the ray), distance, item (null for the terrain) } or null. opts: { terrain = true, filter(item) } */
  raycast(o, d, far = 100, { terrain = true, filter = null } = {}) {
    let bd = far, hit = null; box.makeEmpty().expandByPoint(o).expandByPoint(v1.copy(d).multiplyScalar(far).add(o));
    for (const it of this.near(box, (this._r ??= []))) {
      if (filter && !filter(it)) continue; ray.origin.copy(o).applyMatrix4(it.inv); ray.direction.copy(d).applyQuaternion(it.qi).normalize();
      const h = it.shape.bvh.raycastFirst(ray, THREE.DoubleSide, 0, bd / it.s); if (h && h.distance * it.s < bd) { bd = h.distance * it.s; hit = { point: null, normal: h.face.normal.clone().applyQuaternion(it.q).normalize(), distance: bd, item: it }; }
    }
    if (hit) { hit.point = d.clone().multiplyScalar(bd).add(o); if (hit.normal.dot(d) > 0) hit.normal.negate(); }
    if (terrain) { const t = this.rayTerrain(o, d, bd); if (t !== null && t < bd) { const point = d.clone().multiplyScalar(t).add(o); hit = { point, normal: this.normal(point.x, point.z), distance: t, item: null }; } }
    return hit;
  }
  rayTerrain(o, d, far) {
    if (Math.hypot(d.x, d.z) < 1e-5) { const t = (o.y - this.height(o.x, o.z)); return d.y < 0 && t >= 0 && t <= far ? t : null; }
    if (o.y < this.height(o.x, o.z)) return null;
    let a = 0, st = .4; while (a < far) { const b = Math.min(far, a + st); if (o.y + d.y * b < this.height(o.x + d.x * b, o.z + d.z * b)) { let lo = a, hi = b; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; o.y + d.y * m < this.height(o.x + d.x * m, o.z + d.z * m) ? hi = m : lo = m; } return hi; } a = b; st = Math.min(4, st * 1.12); }
    return null;
  }
  /** highest surface under (x, y+up, z) and above y-down: { point, normal, item } or null */
  ground(x, y, z, up = .6, down = 3, opts) { return this.raycast(P1.set(x, y + up, z), P2.set(0, -1, 0), up + down, opts); }
  /** is the straight line between two points free? */
  clear(a, b, opts) { const d = v4.copy(b).sub(a), l = d.length(); return l < 1e-4 || !this.raycast(a, d.divideScalar(l).clone(), l, opts); }

  /**
   * Pushes a vertical capsule (feet at pos, total height h, radius r) out of the meshes, in place. The terrain is not included: use ground().
   * Returns the list of contacts [{ normal, depth, item }]. Call it a few times per step when moving fast.
   */
  capsule(pos, r, h, { filter = null, out = [] } = {}) {
    out.length = 0; box.min.set(pos.x - r, pos.y, pos.z - r); box.max.set(pos.x + r, pos.y + h, pos.z + r); const list = this.near(box, (this._c ??= []));
    for (const it of list) {
      if (filter && !filter(it)) continue; const R = r / it.s; let depth = 0; const nrm = v3.set(0, 0, 0);
      wseg.start.set(pos.x, pos.y + r, pos.z); wseg.end.set(pos.x, pos.y + h - r, pos.z); seg.start.copy(wseg.start).applyMatrix4(it.inv); seg.end.copy(wseg.end).applyMatrix4(it.inv); const s0 = v4.copy(seg.start);
      it.shape.bvh.shapecast({
        intersectsBounds: b => { box.makeEmpty().expandByPoint(seg.start).expandByPoint(seg.end).expandByScalar(R); return b.intersectsBox(box); },
        intersectsTriangle: tri => { const d = tri.closestPointToSegment(seg, v1, v2); if (d < R) { const k = R - d, n = v2.sub(v1); if (d < 1e-6) tri.getNormal(n); else n.divideScalar(d); seg.start.addScaledVector(n, k); seg.end.addScaledVector(n, k); if (k > depth) { depth = k; nrm.copy(n); } } },
      });
      if (depth > 0) { const move = seg.start.clone().sub(s0).applyQuaternion(it.q).multiplyScalar(it.s); pos.add(move); out.push({ normal: nrm.clone().applyQuaternion(it.q), depth: depth * it.s, item: it }); }
    }
    return out;
  }
}
