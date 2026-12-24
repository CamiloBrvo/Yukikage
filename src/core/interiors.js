// Interiors and outside dressing of the houses. A furnished room is drawn only when it can be seen: the lens or the hero is in it, or one of its doors is open in front of the lens.
// With the doors shut the shell hides everything, so 27 rooms cost nothing in the street.
import * as THREE from 'three';
import { DRESS } from './catalog.js';
import { Pool } from './instances.js';
import { Collision } from './collision.js';
const v = new THREE.Vector3(), F = new THREE.Frustum(), M = new THREE.Matrix4();

/** places in_<id> and fa_<id> at the matrix of house `obj`; dress: Map name -> glTF node. Missing ones are skipped */
export function addDress(W, scene, obj, dress, id, readAsset, anchors) {
  for (const kind of ['in_', 'fa_']) {
    const n = kind + id, root = dress.get(n); if (!root) continue; const a = readAsset(root), cn = dress.get(n + '_col'), l1 = dress.get(n + '_lod1');
    if (cn) { const g = []; cn.position.set(0, 0, 0); cn.updateMatrixWorld(true); cn.traverse(o => o.isMesh && g.push(o.geometry.clone().applyMatrix4(o.matrixWorld))); if (g.length) (obj.extra ??= []).push(W.col.add(Collision.shape(g), obj.matrix, { kind: obj.name, ref: obj, dress: n })); }
    anchors(a.anchors); obj[kind + 'done'] = true;
    if (kind === 'in_') W.interiors.add(obj, a.parts); else W.pools.push(new Pool(n, l1 ? [a.parts, readAsset(l1).parts] : [a.parts], [obj.matrix], DRESS.fa, scene));
  }
}

export class Interiors {
  constructor(G, W) { this.G = G; this.W = W; this.list = []; this.warm = 3; }
  add(obj, parts) {
    const group = new THREE.Group(); group.matrixAutoUpdate = false; group.matrix.copy(obj.matrix); group.name = `in_${obj.name}_${obj.i + 1}`;
    for (const p of parts) { const m = new THREE.Mesh(p.geometry, p.material); m.receiveShadow = true; m.castShadow = false; m.matrixAutoUpdate = false; m.layers.set(2); group.add(m); }   // layer 2: the lake mirror and the sun skip them
    this.list.push({ obj, group, rooms: [], doors: [] });
  }
  /** once all rooms and doors are known */
  finish(scene) {
    const { W } = this;
    for (const it of this.list) { scene.add(it.group); it.group.updateMatrixWorld(true); it.rooms = W.rooms.filter(r => r.obj === it.obj); it.doors = it.obj.doors; }
    // a house without its furniture yet: one plain lamp per room, so that nobody walks into the dark
    for (const r of W.rooms) if (DRESS.houses.includes(r.kind) && !W.lamps.some(l => l.obj === r.obj && inside(r, l.pos, 0))) W.lamps.push({ pos: r.center.clone().setY(r.center.y + r.half.y * .45), obj: r.obj, on: true, color: 'warm', radius: 7, power: .8, kind: r.kind, auto: true });
  }
  update() {
    const { G } = this; if (this.warm > 0) { this.warm--; for (const it of this.list) { it.group.visible = true; for (const m of it.group.children) m.frustumCulled = this.warm === 0; } return; }   // the first frames of the title screen draw everything once: no hitch at the first open door
    const c = G.camera.position, pr = G.player?.room?.obj; F.setFromProjectionMatrix(M.multiplyMatrices(G.camera.projectionMatrix, G.camera.matrixWorldInverse));
    for (const it of this.list) it.group.visible = this.seen(it, c, pr);
  }
  seen(it, c, pr) {
    if (it.obj === pr) return true; if (it.obj.pos.distanceToSquared(c) > DRESS.through * DRESS.through) return false;
    for (const r of it.rooms) if (inside(r, c, .5)) return true;
    for (const d of it.doors) if (d.open > .001) { const r = it.rooms[0]; if (!r) return true; v.copy(d.center).sub(c); const out = (d.center.x - r.center.x) * v.x + (d.center.z - r.center.z) * v.z; if (out < 0 && (v.length() < 3 || F.intersectsSphere(sph.set(d.center, 1.9)))) return true; }   // the lens is on the outer side of an open door that is in view
    return false;
  }
}
const sph = new THREE.Sphere();
const inside = (r, p, e) => { const dx = p.x - r.center.x, dz = p.z - r.center.z, c = Math.cos(r.ry), s = Math.sin(r.ry); return Math.abs(p.y - r.center.y) < r.half.y + e && Math.abs(c * dx - s * dz) < r.half.x + e && Math.abs(s * dx + c * dz) < r.half.z + e; };
