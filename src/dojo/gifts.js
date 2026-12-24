// Three modest things the dojo gives: an indigo sash, a bronze sword guard, a calligraphy on the wall of the hall. Looks only: no number of the game depends on them.
import * as THREE from 'three';
import { actorMaterial, gameMaterial } from '../render/materials.js';
import { V, fwd } from '../combat/util.js';
const paint = (name, color, o = {}) => Object.assign(new THREE.MeshStandardMaterial({ color, roughness: .85, ...o }), { name });

export class Gifts {
  constructor(D) { this.D = D; this.have = new Map(); }
  sync(list) { for (const [id, o] of this.have) if (!list.includes(id)) { o?.removeFromParent(); this.have.delete(id); } for (const id of list) if (!this.have.has(id) && this[id]) this.have.set(id, this[id]()); }
  sash() {
    const a = this.D.C.P.actor, h = a.bones.hips; if (!h) return null; const m = actorMaterial(paint('dojo_sash', '#24365f'), { skinned: false }), g = new THREE.Group(), band = new THREE.CylinderGeometry(1, 1.04, .055, 28, 1, true); band.scale(.158, 1, .128); g.add(new THREE.Mesh(band, m)); m.side = THREE.DoubleSide;
    for (const [x, l, r] of [[.05, .27, .12], [.085, .21, .3]]) { const t = new THREE.Mesh(new THREE.BoxGeometry(.034, l, .006).translate(0, -l / 2, 0), m); t.position.set(x, .012, .127); t.rotation.set(-.1, 0, r); g.add(t); } const k = new THREE.Mesh(new THREE.SphereGeometry(.026, 10, 8), m); k.scale.set(1.2, .9, .7); k.position.set(.062, .004, .132); g.add(k); g.traverse(o => { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; });
    a.root.updateMatrixWorld(true); h.getWorldPosition(g.position); g.position.y += .055; g.rotation.y = a.root.rotation.y; this.D.G.scene.add(g); g.updateMatrixWorld(true); h.attach(g); return g;
  }
  tsuba() { const k = this.D.C.P.actor.katana, m = new THREE.Mesh(new THREE.CylinderGeometry(.0445, .0445, .0065, 8), actorMaterial(paint('dojo_tsuba', '#7a5a2c', { metalness: .75, roughness: .42 }), { skinned: false })); m.position.y = .112; m.rotation.y = .39; m.castShadow = true; m.frustumCulled = false; k.add(m); return m; }
  scroll() {
    const D = this.D, c = document.createElement('canvas'); c.width = 160; c.height = 480; const g = c.getContext('2d'); g.fillStyle = '#4b5a4e'; g.fillRect(0, 0, 160, 480); g.fillStyle = '#e6dfcd'; g.fillRect(14, 46, 132, 388); for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${i % 2 ? '120,100,70' : '255,250,235'},.10)`; g.fillRect(14 + Math.random() * 130, 46 + Math.random() * 386, 1 + Math.random() * 9, 1); }
    g.fillStyle = '#17181b'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 112px "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", serif'; ['残', '心'].forEach((s, i) => { g.save(); g.translate(80, 142 + i * 136); g.rotate(i ? .03 : -.035); g.fillText(s, 0, 0); g.restore(); }); g.fillStyle = '#a92c1e'; g.fillRect(104, 384, 26, 30); g.strokeStyle = '#e6dfcd'; g.lineWidth = 2; g.strokeRect(109, 389, 16, 20);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const col = D.W.col; let spot = null; // a flat piece of wall in the hall, away from the doors
    for (const [ox, oz, dx, dz] of [[-4.3, -2, 0, -1], [4.3, -2, 0, -1], [-3.6, -2, 0, -1], [3.6, -2, 0, -1], [4, 0, 1, 0], [4, 2, 1, 0], [4, -2, 1, 0], [-4, 2, -1, 0]]) { const y0 = 2.5, d = D.dir(dx, dz), hits = [[-.25, -.75], [.25, -.75], [0, 0], [-.25, .7], [.25, .7]].map(([s, y]) => col.raycast(D.at(ox + dz * s, y0 + y, oz + dx * s), d, 6, { terrain: false })); if (hits.some(h => !h || h.item?.kind === 'door' || Math.abs(h.distance - hits[2].distance) > .035)) continue; spot = { p: hits[2].point.clone().addScaledVector(d, -.02 - Math.max(0, ...hits.map(h => hits[2].distance - h.distance))), ry: Math.atan2(-d.x, -d.z) }; break; } if (!spot) return null;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(.5, 1.5), gameMaterial(Object.assign(new THREE.MeshStandardMaterial({ map: t, roughness: .95 }), { name: 'dojo_scroll' }))), rod = gameMaterial(paint('dojo_rod', '#3a2a1e')); m.position.copy(spot.p); m.rotation.y = spot.ry; for (const y of [-.75, .75]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(.013, .013, .56, 8).rotateZ(Math.PI / 2), rod); r.position.set(0, y, .006); m.add(r); } m.traverse(o => { o.receiveShadow = true; }); D.G.scene.add(m); m.updateMatrixWorld(true); this.scrollAt = spot; return m;
  }
}
/** wooden weapons that no model offers: practice lance with a cloth tip, heavy club */
export function pole(kind) {
  const w = actorMaterial(paint('dojo_wood', '#7c5a38', { roughness: .7 }), { skinned: false }), g = new THREE.Group(), add = (geo, m) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; g.add(o); }; if (kind === 'lance') { add(new THREE.CylinderGeometry(.013, .016, 2.15, 9).translate(0, .42, 0), w); add(new THREE.SphereGeometry(.05, 12, 9).translate(0, 1.5, 0), actorMaterial(paint('dojo_cloth', '#cfc6b2'), { skinned: false })); } else add(new THREE.CylinderGeometry(.052, .02, 1.12, 8).translate(0, .4, 0), w); return g;
}
