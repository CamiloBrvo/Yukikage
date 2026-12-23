// Assembles the world: height field, terrain chunks, instanced models with LOD, colliders, doors, lamps, rooms and anchors.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { CATALOG } from './catalog.js';
import { standIn } from './greybox.js';
import { Pool, cullPools } from './instances.js';
import { Collision } from './collision.js';
import { devLayout } from './devlayout.js';
import { gameMaterial, terrainMaterial } from '../render/materials.js';

const BASE = import.meta.env.BASE_URL, tick = () => new Promise(r => setTimeout(r)), params = new URLSearchParams(location.search);
const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), files = new Map();
/** loads public/models/<name>.glb once; resolves to null when it does not exist yet */
export function loadModel(name) { if (!files.has(name)) files.set(name, params.has('greybox') ? Promise.resolve(null) : gltf.loadAsync(`${BASE}models/${name}.glb`).catch(e => (console.info(`[world] ${name}.glb unavailable, using stand-ins (${e.message.slice(0, 80)})`), null))); return files.get(name); }
const PART = /^door_/, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

/** one glTF asset root -> { parts, doors, anchors } in the asset's own space */
function readAsset(root) {
  root.position.set(0, 0, 0); root.updateMatrixWorld(true); const parts = [], doors = [], anchors = [];
  const mesh = (o, m) => { const g = o.geometry.clone().applyMatrix4(m), n = o.material.name; return { geometry: g, material: gameMaterial(o.material, { wind: !!g.attributes._wind, name: n }), name: n, shadow: !/^(glow_|glass_)/.test(n) }; };
  const walk = o => { if (o !== root && PART.test(o.name)) { const inv = o.matrixWorld.clone().invert(), ps = []; o.traverse(c => c.isMesh && ps.push(mesh(c, inv.clone().multiply(c.matrixWorld)))); doors.push({ name: o.name, matrix: o.matrixWorld.clone(), parts: ps, slide: o.userData.slide ?? -1, box: null }); return; }
    if (o.name.startsWith('anchor_')) { const s = V(); o.getWorldScale(s); anchors.push([o.name, o.getWorldPosition(V()).toArray(), s.toArray(), new THREE.Euler().setFromRotationMatrix(o.matrixWorld, 'YXZ').y, o.userData]); }
    else if (o.isMesh) parts.push(mesh(o, o.matrixWorld)); for (const c of o.children) walk(c); };
  walk(root); return { parts, doors, anchors };
}

export async function loadWorld(G, onProgress = () => {}) {
  const { scene } = G;
  // ---- level
  let layout = null, field = null; if (!params.has('greybox') || params.has('level')) { try { layout = await fetch(`${BASE}layout.json`).then(r => r.ok && /json/.test(r.headers.get('content-type') || 'json') ? r.json() : null); field = layout && new Float32Array(await fetch(`${BASE}field.bin`).then(r => r.arrayBuffer())); } catch { layout = null; } }
  if (!layout || !field || field.length !== layout.n * layout.n * 4) { console.info('[world] no level yet, using the development layout'); ({ layout, field } = devLayout()); }
  const N = layout.n, S = layout.size;
  /** bilinear field lookup. c: 0 height, 1 path (0..1), 2 snow depth (0..1), 3 forest floor (0..1) */
  const sample = (x, z, c = 0) => { const u = Math.min(Math.max((x / S + .5) * (N - 1), 0), N - 1.001), v = Math.min(Math.max((z / S + .5) * (N - 1), 0), N - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = (j * N + i) * 4 + c; return (field[k] * (1 - a) + field[k + 4] * a) * (1 - b) + (field[k + N * 4] * (1 - a) + field[k + N * 4 + 4] * a) * b; };
  const height = (x, z) => sample(x, z, 0), col = new Collision(height);
  const W = { layout, field, N, S, sample, height, water: layout.water ?? 0, col, lib: {}, pools: [], objects: [], doors: [], lamps: [], rooms: [], fires: [], anchors: [] };
  onProgress(.1); await tick();
  terrainChunks(W, scene); onProgress(.2); await tick();

  // ---- models
  const wanted = Object.keys(layout.objects).filter(n => CATALOG[n] || console.warn('[world] unknown asset in layout:', n)), sources = [...new Set(wanted.map(n => CATALOG[n].file))]; let got = 0;
  const glbs = Object.fromEntries(await Promise.all(sources.map(async f => { const g = await loadModel(f); onProgress(.2 + .5 * ++got / sources.length); return [f, g]; })));
  await tick(); const colGeo = {};
  for (const n of wanted) {
    const c = CATALOG[n], g = glbs[c.file], find = k => g?.scene.children.find(o => o.name === k), root = find(n); let a;
    if (root) { const main = readAsset(root), l1 = find(n + '_lod1'), l2 = find(n + '_lod2'), cn = find(n + '_col'); a = { lods: [main.parts, l1 && readAsset(l1).parts, l2 && readAsset(l2).parts].filter(Boolean), doors: main.doors, anchors: main.anchors, col: [] };
      if (c.col !== 'none') { if (cn) { cn.updateMatrixWorld(true); cn.traverse(o => o.isMesh && a.col.push(o.geometry.clone().applyMatrix4(o.matrixWorld))); } else { if (c.col === 'node') console.warn(`[world] ${n} has no ${n}_col, colliding with its last LOD`); a.col = a.lods.at(-1).map(p => p.geometry); } } }
    else { const s = standIn(n, c); a = { ...s, lods: s.lods.map(l => l.map(p => ({ ...p, name: p.material.name, material: gameMaterial(p.material, { name: p.material.name }) }))), doors: s.doors.map(d => ({ name: d.name, matrix: new THREE.Matrix4().makeTranslation(...d.pos), slide: d.slide, parts: d.parts.map(p => ({ ...p, material: gameMaterial(p.material, { name: p.material.name }) })) })), anchors: s.anchors.map(([k, p, sc]) => [k, p, sc ?? [1, 1, 1], 0, {}]) }; if (g) console.warn(`[world] ${c.file}.glb has no node ${n}`); }
    W.lib[n] = a; if (a.col.length) colGeo[n] = Collision.shape(a.col); for (const d of a.doors) d.shape = Collision.shape(d.parts.map(p => p.geometry));
  }
  onProgress(.8); await tick();

  // ---- placement
  const q = new THREE.Quaternion(), e = new THREE.Euler(), p = V(), s = V();
  for (const n of wanted) {
    const a = W.lib[n], c = CATALOG[n], mats = layout.objects[n].map(([x, y, z, ry = 0, sc = 1, tx = 0, tz = 0]) => new THREE.Matrix4().compose(p.set(x, y, z), q.setFromEuler(e.set(tx, ry, tz, 'YXZ')), s.setScalar(sc)));
    W.pools.push(new Pool(n, a.lods, mats, c.lod, scene));
    mats.forEach((m, i) => { const [x, y, z, ry = 0, sc = 1] = layout.objects[n][i], obj = { name: n, i, matrix: m, pos: V(x, y, z), ry, s: sc, collider: null, doors: [] }; W.objects.push(obj);
      if (colGeo[n]) obj.collider = col.add(colGeo[n], m, { kind: n, ref: obj });
      for (const d of a.doors) obj.doors.push(addDoor(W, scene, obj, d));
      for (const [k, ap, as, ary, ex] of a.anchors) { const pos = V(...ap).applyMatrix4(m), an = { name: k, obj, pos, ry: ry + ary, half: V(...as).multiplyScalar(sc), extras: ex }; W.anchors.push(an);
        if (k.startsWith('anchor_room')) W.rooms.push({ obj, center: pos, half: an.half, ry: an.ry, kind: n });
        else if (k.startsWith('anchor_lamp')) W.lamps.push({ pos, obj, on: true, color: ex.color ?? (/red/.test(n) ? 'red' : 'warm'), radius: ex.radius ?? (/stone|white|post/.test(n) ? 7 : 8), power: ex.power ?? 1, kind: n });
        else if (k.startsWith('anchor_fire')) { const f = { pos, obj, on: true, color: 'fire', radius: 8, power: 1.3, kind: n, fire: true }; W.fires.push(f); W.lamps.push(f); } } });
  }
  /** the room that contains a point, or null */
  W.roomAt = pt => { for (const r of W.rooms) { const dx = pt.x - r.center.x, dz = pt.z - r.center.z, c = Math.cos(r.ry), s = Math.sin(r.ry); if (Math.abs(pt.y - r.center.y) < r.half.y + .3 && Math.abs(c * dx - s * dz) < r.half.x && Math.abs(s * dx + c * dz) < r.half.z) return r; } return null; };
  /** call after changing lamp.on, so the light field is redrawn */
  W.setLamp = (l, on) => { l.on = on; W.lampsDirty = true; G.events.emit('lamp', { lamp: l, on }); }; W.lampsDirty = true;
  W.update = dt => { for (const d of W.doors) d.update(dt); for (const c of W.chunks) c.update(G.camera.position); cullPools(W.pools, G.camera, G.quality.cull); };
  onProgress(.95); await tick(); return W;
}

function addDoor(W, scene, obj, d) {
  const group = new THREE.Group(); for (const p of d.parts) { const m = new THREE.Mesh(p.geometry, p.material); m.castShadow = m.receiveShadow = true; group.add(m); } group.matrixAutoUpdate = false; scene.add(group);
  const base = obj.matrix.clone().multiply(d.matrix), cur = base.clone(), bb = d.shape.g.boundingBox, slide = new THREE.Matrix4();
  const door = { obj, group, name: d.name, open: 0, target: 0, center: bb.getCenter(new THREE.Vector3()).applyMatrix4(base), collider: W.col.add(d.shape, base, { kind: 'door', climb: false }),
    toggle(v = this.target ? 0 : 1) { this.target = v; }, update(dt) { if (this.open === this.target) return; const k = this.target > this.open ? 1 : -1; this.open = Math.min(1, Math.max(0, this.open + k * dt * 1.6)); this.place(); },
    place() { const t = this.open * this.open * (3 - 2 * this.open); cur.copy(base).multiply(slide.makeTranslation(d.slide * t, 0, 0)); group.matrix.copy(cur); group.matrixWorldNeedsUpdate = true; W.col.move(this.collider, cur); } };
  door.place(); W.doors.push(door); door.collider.ref = door; return door;
}

/** 64 m chunks with three densities and skirts that hide the seams */
function terrainChunks(W, scene) {
  const { N, S, field } = W, cell = S / (N - 1), C = 64, n = (N - 1) / C, mat = terrainMaterial(W); W.chunks = []; W.terrain = new THREE.Group(); scene.add(W.terrain);
  const at = (i, j, c = 0) => field[(Math.min(Math.max(j, 0), N - 1) * N + Math.min(Math.max(i, 0), N - 1)) * 4 + c];
  const build = (ci, cj, st) => { const m = C / st, w = m + 3, pos = [], nor = [], col = [], idx = [];
    for (let b = -1; b <= m + 1; b++) for (let a = -1; a <= m + 1; a++) { const sk = a < 0 || b < 0 || a > m || b > m, i = ci * C + Math.min(Math.max(a, 0), m) * st, j = cj * C + Math.min(Math.max(b, 0), m) * st, k = 1;
      pos.push(i * cell - S / 2, at(i, j) - (sk ? st * .9 : 0), j * cell - S / 2); const nx = at(i - k, j) - at(i + k, j), nz = at(i, j - k) - at(i, j + k), l = Math.hypot(nx, 2 * cell, nz); nor.push(nx / l, 2 * cell / l, nz / l); col.push(at(i, j, 1), at(i, j, 2), at(i, j, 3), 1); }
    for (let b = 0; b < m + 2; b++) for (let a = 0; a < m + 2; a++) { const q = b * w + a; if ((a + b) & 1) idx.push(q, q + w, q + 1, q + 1, q + w, q + w + 1); else idx.push(q, q + w, q + w + 1, q, q + w + 1, q + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); g.computeBoundingSphere(); return g; };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const m = new THREE.Mesh(build(i, j, 4), mat), cx = (i + .5) * C * cell - S / 2, cz = (j + .5) * C * cell - S / 2, L = { 4: m.geometry }; m.receiveShadow = m.castShadow = true; W.terrain.add(m);
    W.chunks.push({ mesh: m, cx, cz, st: 4, update(c) { const d = Math.max(Math.abs(c.x - cx), Math.abs(c.z - cz)) - C * cell / 2, st = d < 40 ? 1 : d < 120 ? 2 : 4; if (st !== this.st) { this.st = st; m.geometry = L[st] ??= build(i, j, st); } } }); }
}
