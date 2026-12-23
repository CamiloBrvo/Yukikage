// A character in the scene: model (or a stand-in), animator, weapon sockets. Used for the player, the bandits and the villagers.
import * as THREE from 'three';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { loadModel } from '../core/world.js';
import { actorMaterial } from '../render/materials.js';
import { Animator } from './animator.js';
let meta = null; const loadMeta = () => meta ??= fetch(`${import.meta.env.BASE_URL}models/anims.json`).then(r => r.json()).catch(() => ({}));

/** file: 'samurai' | 'figures' ; node: top-level node to use inside the file (default: the whole scene). Resolves to { root, bones, anim, katana, hat, setWeapon, show, standIn } */
export async function makeActor(G, file, { node = null, tint = 0x8c2a22 } = {}) {
  const [g, a, m] = await Promise.all([loadModel(file), loadModel('anims'), loadMeta()]), root = new THREE.Group(), src = g && (node ? g.scene.getObjectByName(node) : g.scene); let body, standIn = false;
  if (src) { body = SkeletonUtils.clone(src); body.position.set(0, 0, 0); }
  else { standIn = true; body = a ? SkeletonUtils.clone(a.scene) : new THREE.Group(); const mt = new THREE.MeshStandardMaterial({ color: tint, roughness: .8 }), bones = []; body.traverse(o => { if (o.isMesh) o.visible = false; if (o.isBone) bones.push(o); });
    if (bones.length) for (const b of bones) for (const c of b.children) { const l = c.position.length(); if (!c.isBone || l < .05 || b.name === 'root' || /^(coat|scarf|hair|weapon|saya)/.test(c.name)) continue; const w = /spine|chest|hips/.test(b.name) ? .13 : .06, s = new THREE.Mesh(new THREE.CapsuleGeometry(w, Math.max(.01, l - w), 3, 8).translate(0, l / 2, 0), mt); s.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), c.position.clone().normalize()); b.add(s); }
    if (bones.length) { const h = new THREE.Mesh(new THREE.SphereGeometry(.12, 12, 10).translate(0, .11, 0), new THREE.MeshStandardMaterial({ color: 0xd9a57c })); bones.find(b => b.name === 'head')?.add(h); } else { const c = new THREE.Mesh(new THREE.CapsuleGeometry(.3, 1.15), mt); c.position.y = .88; body.add(c); } }
  const bones = {}; let katana = null, hat = null; body.traverse(o => { if (o.isBone) bones[o.name] = o; if (o.name === 'katana') katana = o; if (o.name === 'hat') hat = o; if (o.isMesh && !standIn) { o.material = actorMaterial(o.material); } if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } });
  if (!katana) { katana = new THREE.Group(); katana.name = 'katana'; const st = new THREE.MeshStandardMaterial({ color: 0xc8d0d8, metalness: .6, roughness: .3 }), dk = new THREE.MeshStandardMaterial({ color: 0x1d1a20 }); katana.add(new THREE.Mesh(new THREE.BoxGeometry(.008, .72, .03).translate(0, .48, 0), st), new THREE.Mesh(new THREE.BoxGeometry(.03, .26, .036).translate(0, -.02, 0), dk), new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, .008, 14).translate(0, .11, 0), dk)); katana.traverse(o => { o.castShadow = true; }); }
  root.add(body); G.scene.add(root);
  const act = { root, body, bones, anim: new Animator(body, a?.animations ?? [], m), katana, hat, standIn, inHand: false,
    /** true: in the right hand; false: in the scabbard (guard at the mouth) */
    setWeapon(hand) { this.inHand = hand; const b = hand ? bones.weapon_R : bones.saya; if (!b) { katana.visible = false; return; } b.add(katana); katana.position.set(0, hand ? 0 : -.115, 0); katana.quaternion.identity(); katana.scale.setScalar(1); },
    show(v) { root.visible = v; }, dispose() { root.removeFromParent(); } };
  act.setWeapon(false); return act;
}
