// Small things of the people that no model offers: the quilt over a sleeper, a practice sword, the hole of an ice fisherman.
import * as THREE from 'three';
import { actorMaterial } from '../render/materials.js';
const mats = new Map(), geos = new Map(), INK = ['#2c3a57', '#6b2f33', '#3f5140', '#6d5a34', '#4a3a55'];
const mat = (key, make) => { if (!mats.has(key)) mats.set(key, make()); return mats.get(key); };
/** dyed cotton with a small woven pattern */
function cotton(i) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.fillStyle = INK[i]; g.fillRect(0, 0, 128, 128); g.strokeStyle = 'rgba(232,224,204,.42)'; g.lineWidth = 2.2;
  if (i % 2) for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.beginPath(); g.arc(x * 32 + 16, y * 32 + 16, 9, 0, 7); g.stroke(); } else for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const a = x * 32 + 16, b = y * 32 + 16; g.beginPath(); g.moveTo(a - 8, b); g.lineTo(a + 8, b); g.moveTo(a, b - 8); g.lineTo(a, b + 8); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 4); t.anisotropy = 4; const m = new THREE.MeshStandardMaterial({ map: t, roughness: .95, metalness: 0, side: THREE.DoubleSide }); m.name = 'quilt_' + i; return m;
}
/** a soft hump: high over the body, down to the mattress at its sides and beyond the feet. +z = towards the feet, origin at the chin */
function hump(w, l, h) {
  h = Math.ceil(h * 20) / 20; const k = `${w}|${l.toFixed(1)}|${h}`; if (geos.has(k)) return geos.get(k); const g = new THREE.PlaneGeometry(w, l, 18, 22); g.rotateX(-Math.PI / 2); g.translate(0, 0, l / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) {
    const u = p.getX(i) / (w / 2), v = p.getZ(i) / l, side = Math.max(0, 1 - Math.abs(u) ** 2.6), end = Math.min(1, Math.max(0, 1 - v) / .16) ** .5, neck = .8 + .2 * Math.min(1, v / .2); p.setY(i, .015 + h * side ** .8 * end * neck * (1 - .28 * v) + Math.sin(u * 7 + v * 9) * .009 + Math.sin(v * 23 + u * 3) * .006); p.setX(i, p.getX(i) + Math.sin(v * 8) * .02);
  } g.computeVertexNormals(); geos.set(k, g); return g;
}
/** quilt from the bones of the sleeper: chin to beyond the feet */
export function quilt(G, i, bones, floor, size) {
  const at = b => new THREE.Vector3().setFromMatrixPosition(b.matrixWorld), a = at(bones.head), b = at(bones.hips), f = at(bones.foot_L).lerp(at(bones.foot_R), .5), d = b.clone().sub(a).setY(0); if (d.lengthSq() < .01) return null; d.normalize(); const l = Math.max(.7, f.sub(a).setY(0).dot(d) + .22);
  const top = Math.max(size > .85 ? .34 : .28, ...['shin_L', 'shin_R', 'foot_L', 'foot_R', 'hips'].map(n => bones[n] ? (at(bones[n]).y - floor + .17) / .82 : 0)), m = new THREE.Mesh(hump(size > .85 ? 1.06 : .86, l, Math.min(top, .85)), mat('q' + i % 5, () => actorMaterial(cotton(i % 5), { skinned: false }))); m.position.copy(a).addScaledVector(d, .16).setY(floor); m.rotation.y = Math.atan2(d.x, d.z); m.castShadow = m.receiveShadow = true; m.name = 'quilt'; G.scene.add(m); m.updateMatrixWorld(true); return m;
}
/** a practice sword, grip at the hand, blade along +y */
export function bokken() { const g = new THREE.CylinderGeometry(.011, .015, .92, 7).translate(0, .33, 0), m = new THREE.Mesh(g, mat('wood', () => actorMaterial(Object.assign(new THREE.MeshStandardMaterial({ color: '#6b4527', roughness: .7 }), { name: 'bokken' }), { skinned: false }))), o = new THREE.Group(); m.castShadow = true; o.add(m); return o; }
/** dark water in a ring of piled snow */
export function hole(G, x, y, z) {
  const o = new THREE.Group(), w = new THREE.Mesh(new THREE.CircleGeometry(.27, 22).rotateX(-Math.PI / 2), mat('hole', () => Object.assign(new THREE.MeshStandardMaterial({ color: '#0b1a24', roughness: .12 }), { name: 'hole' }))), r = new THREE.TorusGeometry(.33, .075, 7, 24).rotateX(Math.PI / 2), p = r.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)); p.setY(i, p.getY(i) * (.7 + .4 * Math.sin(a * 5) * Math.sin(a * 2 + 1))); } r.computeVertexNormals();
  const s = new THREE.Mesh(r, mat('rim', () => Object.assign(new THREE.MeshStandardMaterial({ color: '#e9eff6', roughness: .9 }), { name: 'rim' }))); s.receiveShadow = true; w.position.y = .025; o.add(w, s); o.position.set(x, y, z); o.name = 'ice_hole'; G.scene.add(o); o.updateMatrixWorld(true); return o;
}
/** wood of a colour, for the small things below */
const wood = c => mat('w' + c, () => actorMaterial(Object.assign(new THREE.MeshStandardMaterial({ color: c, roughness: .85 }), { name: 'wood' + c }), { skinned: false }));
const box = (o, c, w, h, d, x, y, z, rx = 0) => { const m = new THREE.Mesh(geos.get(`${w}|${h}|${d}`) ?? geos.set(`${w}|${h}|${d}`, new THREE.BoxGeometry(w, h, d)).get(`${w}|${h}|${d}`), wood(c)); m.position.set(x, y, z); m.rotation.x = rx; m.castShadow = m.receiveShadow = true; o.add(m); return m; };
/** the wooden snow shovel of the mountains (kosuki): a long shaft and a flat blade, held like a broom */
export function shovel() { const o = new THREE.Group(), g = geos.get('shaft') ?? geos.set('shaft', new THREE.CylinderGeometry(.015, .018, 1.2, 7)).get('shaft'), m = new THREE.Mesh(g, wood('#8a6a45')); m.position.y = -.18; m.castShadow = true; o.add(m); box(o, '#a07f55', .27, .4, .02, 0, -.93, .01, .1); return o; }
/** a child's sledge: two runners, three slats, a cord */
export function sledge() { const o = new THREE.Group(); for (const s of [-1, 1]) { box(o, '#5d432b', .035, .07, .86, s * .17, .045, 0); box(o, '#5d432b', .035, .06, .2, s * .17, .1, .49, -.65); } for (const z of [-.3, -.02, .26]) box(o, '#94714a', .42, .025, .22, 0, .105, z); o.name = 'sledge'; return o; }
/** a ladder of round wood, foot at the origin, leaning towards +z */
export function ladder(h, lean) { const o = new THREE.Group(), l = Math.hypot(h, lean), t = new THREE.Group(); t.rotation.x = Math.atan2(lean, h); for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.028, .036, l, 7), wood('#6d5235')); m.position.set(s * .21, l / 2, 0); m.castShadow = true; t.add(m); } for (let k = .3; k < l - .1; k += .32) { const m = new THREE.Mesh(geos.get('rung') ?? geos.set('rung', new THREE.CylinderGeometry(.018, .018, .44, 6).rotateZ(Math.PI / 2)).get('rung'), wood('#8a6a45')); m.position.set(0, k, 0); m.castShadow = true; t.add(m); } o.add(t); o.name = 'ladder'; return o; }
