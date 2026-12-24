// What the bandits hold besides their katana: spear, club, bow with its string, knives, quiver (public/models/weapons.glb, made by blender/weapons.py). Sockets: weapon_R of the rig, and its mirror image in the left palm.
import * as THREE from 'three';
import { loadModel } from '../core/world.js';
import { actorMaterial } from '../render/materials.js';
import { V } from './util.js';
const TOP = V(0, 1.18, -.125), LOW = V(0, -.80, -.125), REST = V(0, .19, -.125), UP = V(0, 1, 0), a = V(), b = V(), q = new THREE.Quaternion();

/** a copy of a weapon, or null while the file is missing */
export async function weapon(name) {
  const g = await loadModel('weapons'), src = g?.scene.getObjectByName(name); if (!src) return null; const o = src.clone(true), root = new THREE.Group(); o.position.set(0, 0, 0); o.quaternion.identity(); root.name = name; root.add(o);
  o.traverse(m => { if (m.isMesh) { m.material = actorMaterial(m.material); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; } }); return root;
}
/** socket in the left palm: the mirror image of weapon_R. Call it while the actor still has its rest pose */
function leftSocket(bones) {
  const R = bones.weapon_R, L = bones.hand_L; if (!R || !L) return null; const s = new THREE.Object3D(), m = new THREE.Matrix4(), x = V(), y = V(0, 1, 0).applyQuaternion(R.quaternion), z = V(0, 0, 1).applyQuaternion(R.quaternion); y.x *= -1; z.x *= -1; x.crossVectors(y, z); s.name = 'weapon_L'; s.position.copy(R.position); s.position.x *= -1; s.quaternion.setFromRotationMatrix(m.makeBasis(x, y, z)); L.add(s); return s;
}

/** one bandit's equipment. node = the thing that cuts (or null: his katana) */
export class Gear {
  constructor(e) { this.e = e; this.node = null; this.left = null; this.k = 0; }
  async init() {
    const { e } = this, w = e.k.weapon, B = e.actor.bones; if (!w || !B.weapon_R) return this; this.node = await weapon(w); if (!this.node) return this; this.R = B.weapon_R;
    if (w === 'bow') {
      this.L = leftSocket(B); this.L.add(this.node); this.pts = new Float32Array(12); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.pts, 3).setUsage(THREE.DynamicDrawUsage)); this.cord = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xcfc6b4 })); this.cord.frustumCulled = false; this.node.add(this.cord); this.string(null);
      this.arrow = await weapon('arrow'); if (this.arrow) { this.arrow.visible = false; e.G.scene.add(this.arrow); } const Q = await weapon('quiver'); if (Q && B.chest) { Q.position.set(-.09, .02, -.17); Q.rotation.set(.12, 0, .42); B.chest.add(Q); }
    } else this.hang();
    if (e.k.pair && B.hand_L) { this.L = leftSocket(B); this.left = await weapon(w); this.L.add(this.left); this.left.visible = false; this.freeLeft(); }
    return this;
  }
  hang() { const n = this.node; this.R.add(n); n.position.set(0, 0, 0); n.quaternion.identity(); n.scale.setScalar(1); }
  /** the clips of the sword hold the hilt with both hands: the left one gets a guard of its own, open in front of the chest */
  freeLeft() {
    const A = this.e.anim, B = this.e.actor.bones, take = (clip, t, names) => { const c = A.clips.get(clip); return c ? names.map(n => { const tr = c.hi.tracks.find(x => x.name === n + '.quaternion'); if (!tr || !B[n]) return null; return [B[n], new THREE.Quaternion().fromArray(tr.createInterpolant(new Float32Array(4)).evaluate(t))]; }).filter(Boolean) : []; };
    const arm = take('grab', .30, ['clavicle_L', 'upperarm_L', 'forearm_L', 'hand_L']), fist = take('c_idle', 0, ['fingers1_L', 'fingers2_L', 'thumb_L']), after = A.after; A.after = dt => { after?.(dt); const w = this.leftW = THREE.MathUtils.damp(this.leftW ?? 0, this.e.armed && !this.e.dead ? 1 : 0, 10, dt); if (w > .01) for (const [b, r] of [...arm, ...fist]) b.quaternion.slerp(r, w * .92); };
  }
  /** v: out and ready */
  arm(v) { const n = this.node; if (!n) return; if (this.e.k.weapon === 'bow') { this.L.add(n); n.position.set(0, 0, 0); n.quaternion.identity(); return; } this.hang(); n.visible = v || this.e.k.weapon !== 'knife'; if (this.left) this.left.visible = v; }
  /** at rest a long weapon is carried upright, in a fight the clips place it. The bow string follows the hand */
  update(dt) {
    const { e, node: n } = this; if (!n || e.dropped) return; const w = e.k.weapon;
    if (w === 'spear' || w === 'club') { this.k = THREE.MathUtils.damp(this.k, e.ready || e.act || e.dead ? 0 : 1, 9, dt); q.setFromAxisAngle(a.set(1, 0, 0), -1.42); n.quaternion.identity().slerp(q, this.k); n.position.set(0, 0, w === 'spear' ? .16 * this.k : 0); }
    if (w === 'bow') { const on = this.drawn; if (on) { this.R.getWorldPosition(a); n.updateWorldMatrix(true, false); this.string(n.worldToLocal(b.copy(a))); if (this.arrow) { this.arrow.visible = e.actor.root.visible; this.arrow.position.copy(a); this.L.getWorldPosition(b).addScaledVector(UP, .02); this.arrow.quaternion.setFromUnitVectors(UP, b.sub(a).normalize()); } } else if (this.was) this.string(null); this.was = on; if (this.arrow && !on) this.arrow.visible = false; }
  }
  string(p) { const m = p ?? REST, a = this.pts; TOP.toArray(a, 0); m.toArray(a, 3); m.toArray(a, 6); LOW.toArray(a, 9); this.cord.geometry.attributes.position.needsUpdate = true; }
}
