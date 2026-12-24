// Assembles the world: height field, terrain chunks, instanced models with LOD, colliders, doors, lamps, rooms and anchors.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { CATALOG, DRESS } from './catalog.js';
import { standIn } from './greybox.js';
import { Pool, cullPools, CLOSED } from './instances.js';
import { Interiors, addDress } from './interiors.js';
import { Collision } from './collision.js';
import { devLayout } from './devlayout.js';
import { decodeField, buildTerrain } from './terrain.js';
import { gameMaterial } from '../render/materials.js';

const BASE = import.meta.env.BASE_URL, tick = () => new Promise(r => setTimeout(r)), params = new URLSearchParams(location.search);
const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), files = new Map();
/** arch_houses_out.py stores colours as 8-bit square roots of value/color and UVs as 16-bit fractions of +-uv (asset.extras.pack): opens them again as floats */
function unpack(g) {
  const x = g.asset?.extras; if (!x?.pack) return g; const done = new Map(), open = (a, n, f) => { if (!done.has(a)) { const o = new Float32Array(a.count * n); for (let i = 0; i < a.count; i++) for (let k = 0; k < n; k++) o[i * n + k] = f(a.getComponent(i, k)); done.set(a, new THREE.BufferAttribute(o, n)); } return done.get(a); };
  g.scene.traverse(o => { const q = o.isMesh && o.geometry.attributes; if (!q) return; if (q.color) o.geometry.setAttribute('color', open(q.color, 3, v => v * v * x.color)); if (q.uv) o.geometry.setAttribute('uv', open(q.uv, 2, v => (v * 2 - 1) * x.uv)); }); return g;
}
/** loads public/models/<name>.glb once; resolves to null when it does not exist yet */
export function loadModel(name) { if (!files.has(name)) files.set(name, params.has('greybox') ? Promise.resolve(null) : gltf.loadAsync(`${BASE}models/${name}.glb`).then(unpack).catch(e => (console.info(`[world] ${name}.glb unavailable, using stand-ins (${e.message.slice(0, 80)})`), null))); return files.get(name); }
const PART = /^door_/, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

/** one glTF asset root -> { parts, doors, anchors } in the asset's own space */
function readAsset(root) {
  root.position.set(0, 0, 0); root.updateMatrixWorld(true); const parts = [], doors = [], anchors = [];
  const hang = /^(lantern_(red|white)|cloth_a)/.test(root.name) ? new THREE.Box3().setFromObject(root) : null;
  const mesh = (o, m) => { const g = o.geometry.clone().applyMatrix4(m), n = o.material.name; if (hang && !g.attributes._wind) { const p = g.attributes.position, H = hang.max.y - hang.min.y, a = new Float32Array(p.count); for (let i = 0; i < p.count; i++) a[i] = Math.max(0, (hang.max.y - p.getY(i)) / H) * H * .30; g.setAttribute('_wind', new THREE.BufferAttribute(a, 1)); } return { geometry: g, material: gameMaterial(o.material, { wind: !!g.attributes._wind, name: n }), name: n, shadow: !/^(glow_|glass_)/.test(n) }; };
  const walk = o => { if (o !== root && PART.test(o.name)) { const inv = o.matrixWorld.clone().invert(), ps = []; o.traverse(c => c.isMesh && ps.push(mesh(c, inv.clone().multiply(c.matrixWorld)))); doors.push({ name: o.name, matrix: o.matrixWorld.clone(), parts: ps, slide: o.userData.slide ?? -1, pair: o.userData.pair ?? null, box: null }); return; }
    if (o.name.startsWith('anchor_')) { const s = V(); o.getWorldScale(s); anchors.push([o.name, o.getWorldPosition(V()).toArray(), s.toArray(), new THREE.Euler().setFromRotationMatrix(o.matrixWorld, 'YXZ').y, o.userData]); }
    else if (o.isMesh) parts.push(mesh(o, o.matrixWorld)); for (const c of o.children) walk(c); };
  walk(root); return { parts, doors, anchors };
}

export async function loadWorld(G, onProgress = () => {}) {
  const { scene } = G;
  // ---- level
  let layout = null, field = null; if (!params.has('greybox') || params.has('level')) { try { layout = await fetch(`${BASE}layout.json`).then(r => r.ok && /json/.test(r.headers.get('content-type') || 'json') ? r.json() : null); field = layout && decodeField(await fetch(`${BASE}field.bin`).then(r => r.arrayBuffer())); } catch { layout = null; } }
  if (!layout || !field || field.length !== layout.n * layout.n * 4) { console.info('[world] no level yet, using the development layout'); ({ layout, field } = devLayout()); }
  const N = layout.n, S = layout.size;
  /** bilinear field lookup. c: 0 height, 1 path (0..1), 2 snow depth (0..1), 3 forest floor (0..1) */
  const sample = (x, z, c = 0) => { const u = Math.min(Math.max((x / S + .5) * (N - 1), 0), N - 1.001), v = Math.min(Math.max((z / S + .5) * (N - 1), 0), N - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = (j * N + i) * 4 + c; return (field[k] * (1 - a) + field[k + 4] * a) * (1 - b) + (field[k + N * 4] * (1 - a) + field[k + N * 4 + 4] * a) * b; };
  const height = (x, z) => sample(x, z, 0), col = new Collision(height);
  const W = { layout, field, N, S, sample, height, water: layout.water ?? 0, col, lib: {}, pools: [], objects: [], doors: [], lamps: [], rooms: [], fires: [], anchors: [], interiors: null };
  onProgress(.1); await tick();
  buildTerrain(W, scene); onProgress(.2); await tick();

  // ---- models
  const wanted = Object.keys(layout.objects).filter(n => CATALOG[n] || console.warn('[world] unknown asset in layout:', n)), sources = [...new Set([...wanted.map(n => CATALOG[n].file), ...DRESS.files])]; let got = 0;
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
      addAnchors(W, obj, a.anchors); });
  }
  // ---- what makes every house its own: in_<house>_<n> (furniture) and fa_<house>_<n> (outside dressing), n = place in the layout, from 1
  W.interiors = new Interiors(G, W); const dress = new Map(); for (const f of DRESS.files) for (const o of glbs[f]?.scene.children ?? []) if (/^(in|fa)_/.test(o.name)) dress.set(o.name, o);
  for (const obj of W.objects) if (DRESS.houses.includes(obj.name)) { const id = `${obj.name}_${obj.i + 1}`; addDress(W, scene, obj, dress, id, readAsset, a => addAnchors(W, obj, a)); }
  W.interiors.finish(scene); doorPools(W, scene); await tick();
  /** the room that contains a point, or null */
  W.roomAt = pt => { for (const r of W.rooms) { const dx = pt.x - r.center.x, dz = pt.z - r.center.z, c = Math.cos(r.ry), s = Math.sin(r.ry); if (Math.abs(pt.y - r.center.y) < r.half.y + .3 && Math.abs(c * dx - s * dz) < r.half.x && Math.abs(s * dx + c * dz) < r.half.z) return r; } return null; };
  /** call after changing lamp.on, so the light field is redrawn */
  W.setLamp = (l, on) => { l.on = on; W.lampsDirty = true; G.events.emit('lamp', { lamp: l, on }); }; W.lampsDirty = true;
  W.update = dt => { for (const d of W.doors) d.update(dt); W.updateTerrain(G.camera.position); shutIn(G, W); cullPools(W.pools, G.camera, G.quality.cull); farThings(G, W); W.interiors.update(); };
  onProgress(.95); await tick(); return W;
}

/** anchors of an asset (or of the dressing of a house) placed with their object: rooms, lamps, fires, seats ... */
function addAnchors(W, obj, list) { const { matrix: m, name: n, ry, s: sc } = obj;
  for (const [k, ap, as, ary, ex] of list) { const pos = V(...ap).applyMatrix4(m), an = { name: k, obj, pos, ry: ry + ary, half: V(...as).multiplyScalar(sc), extras: ex }; W.anchors.push(an);
        if (k.startsWith('anchor_room')) W.rooms.push({ obj, center: pos, half: an.half, ry: an.ry, kind: n });
        else if (k.startsWith('anchor_lamp')) W.lamps.push({ pos, obj, on: true, color: ex.color ?? (/red/.test(n) ? 'red' : 'warm'), radius: ex.radius ?? (/stone|white|post/.test(n) ? 7 : 8), power: ex.power ?? 1, kind: n });
        else if (k.startsWith('anchor_fire')) { const f = { pos, obj, on: true, color: 'fire', radius: 8, power: 1.3, kind: n, fire: true }; W.fires.push(f); W.lamps.push(f); } }
}

function addDoor(W, scene, obj, d) {
  // drawn by a pool shared by all the doors of this kind (doorPools); the meshes of the group are only there to be found by rays and to carry what is hung on a door
  const group = new THREE.Group(); for (const p of d.parts) { const m = new THREE.Mesh(p.geometry, p.material); m.visible = false; m.receiveShadow = true; group.add(m); } group.matrixAutoUpdate = false; scene.add(group);
  const base = obj.matrix.clone().multiply(d.matrix), cur = base.clone(), bb = d.shape.g.boundingBox, slide = new THREE.Matrix4();
  const door = { obj, group, name: d.name, open: 0, target: 0, center: bb.getCenter(new THREE.Vector3()).applyMatrix4(base), collider: W.col.add(d.shape, base, { kind: 'door', climb: false }),
    toggle(v = this.target ? 0 : 1) { this.target = v; if (this.pair) this.pair.target = v; }, update(dt) { if (this.open === this.target) return; const k = this.target > this.open ? 1 : -1; this.open = Math.min(1, Math.max(0, this.open + k * dt * 1.6)); this.place(); },
    place() { const t = this.open * this.open * (3 - 2 * this.open); cur.copy(base).multiply(slide.makeTranslation(d.slide * t, 0, 0)); group.matrix.copy(cur); group.matrixWorldNeedsUpdate = true; W.col.move(this.collider, cur); const q = this.pool; if (q) { cur.toArray(q.mat, this.pi * 16); mid.copy(q.ball).applyMatrix4(cur); q.sph[this.pi * 4] = mid.x; q.sph[this.pi * 4 + 1] = mid.y; q.sph[this.pi * 4 + 2] = mid.z; } } };
  door.parts = d.parts; door.place(); W.doors.push(door); door.collider.ref = door; if (d.pair) { const o = obj.doors.find(o => o.name === d.pair); if (o) { o.pair = door; door.pair = o; } } return door;
}
const mid = new THREE.Vector3();
/** one instanced pool per kind of door: drawn, culled and shadowed like the rest of the world */
function doorPools(W, scene) {
  const kinds = new Map(); for (const d of W.doors) { const k = `door:${d.obj.name}/${d.name}`; if (!kinds.has(k)) kinds.set(k, []); kinds.get(k).push(d); }
  for (const [k, l] of kinds) { const p = new Pool(k, [l[0].parts], l.map(d => d.group.matrix), [1e9], scene), b = new THREE.Box3(); for (const q of l[0].parts) b.union(q.geometry.boundingBox); p.ball = b.getCenter(new THREE.Vector3()); W.pools.push(p); l.forEach((d, i) => { d.pool = p; d.pi = i; d.parts = null; }); }
}

/** the lens and the hero stand in one house and its doors are shut: what lies outside is not drawn (the shell hides all of it, tools/houses-shut.mjs checks that). */
function shutIn(G, W) {
  const c = G.camera.position, r = W.roomAt(c), o = r?.obj, C = CLOSED, hero = G.player?.room; C.on = false; C.open = !!o && DRESS.shut.includes(o.name); if (o && (DRESS.houses.includes(o.name) || DRESS.shut.includes(o.name)) && o.doors.length && !(hero && hero.obj !== o)) { C.on = true; for (const d of o.doors) if (d.open > .001 || d.target) C.on = false; }
  if (C.on) { const p = W.shells ??= new Map(W.pools.map(p => [p.name, p])), S = p.get(o.name).sph, i = o.i * 4; C.x = S[i]; C.y = S[i + 1]; C.z = S[i + 2]; C.r = S[i + 3] + (C.open ? 42 : 0); } if (C.on !== C.was || C.on) { C.was = C.on; for (const m of W.terrain.children) { if (C.on) { const b = m.geometry.boundingSphere; if (b && Math.hypot(b.center.x - C.x, b.center.y - C.y, b.center.z - C.z) > b.radius + C.r + 35) { if (m.layers.mask) { m.userData.shut = m.layers.mask; m.layers.mask = 0; } } } else if (m.userData.shut) { m.layers.mask = m.userData.shut; m.userData.shut = 0; } } }
}

/** single props that the acts and the people put into the world (chests, jars, torches, tools ...): small ones vanish with distance, like the pools do. Works on the layers of the meshes, so whoever owns them may still show and hide them */
const fv = new THREE.Vector3();
function farThings(G, W) {
  const T = W.things ??= { t: 0, l: [] }, c = G.camera.position; if (G.now > T.t || G.now < T.t - 5) { T.t = G.now + 1; T.l = []; const skip = o => o === W.terrain || o === G.render?.backdrop || o === G.player?.actor?.root || /^(in_|shore|water|lake)/.test(o.name) || o.isInstancedMesh;
    const walk = o => { if (skip(o) || !o.visible) return; if (o.isMesh && !o.isSkinnedMesh && o.castShadow && !o.geometry.isInstancedBufferGeometry) T.l.push(o); for (const q of o.children) walk(q); }; for (const o of G.scene.children) walk(o); }
  const k = G.quality.cull; for (const o of T.l) { const g = o.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); const e = o.matrixWorld.elements, r = g.boundingSphere.radius * Math.hypot(e[0], e[1], e[2]); fv.copy(g.boundingSphere.center).applyMatrix4(o.matrixWorld);
    const far = fv.distanceTo(c) > (22 + r * 60) * k || (CLOSED.on && Math.hypot(fv.x - CLOSED.x, fv.y - CLOSED.y, fv.z - CLOSED.z) > CLOSED.r + r); if (far) { if (o.layers.mask) { o.userData.near = o.layers.mask; o.layers.mask = 0; } } else if (o.userData.near) { if (!o.layers.mask) o.layers.mask = o.userData.near; o.userData.near = 0; } }
}
