// Everything a gesture touches: what the hands hold (needle and cloth, knife, paddle, teapot, chisel), what stands in front of them (chopping block, board, step at a vat), the quilt laid over a sleeper, and people without shoes and hats indoors.
// Hand axes: right hand = bone weapon_R, origin in the palm, +y out of the fist on the thumb side, +z along the knuckles, +x out of the palm. Left hand: the same axes, but +x goes into the back of the hand.
import * as THREE from 'three';
import { actorMaterial } from '../render/materials.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), mats = new Map(), lib = new Map(), a = V(), b = V(), c = V(), q = new THREE.Quaternion(), r = new THREE.Quaternion(), m4 = new THREE.Matrix4();
const once = (map, key, make) => { if (!map.has(key)) map.set(key, make()); return map.get(key); };
const paint = (name, o) => once(mats, name, () => actorMaterial(Object.assign(new THREE.MeshStandardMaterial(o), { name: 'hand_' + name }), { skinned: false }));
const WOOD = () => paint('wood', { color: '#8d6a43', roughness: .82 }), DARK = () => paint('dark', { color: '#4d3522', roughness: .7 }), STEEL = () => paint('steel', { color: '#aab2ba', roughness: .34, metalness: .75 }), CLAY = () => paint('clay', { color: '#4a3a31', roughness: .45 }), PALE = () => paint('pale', { color: '#cfae7c', roughness: .8 }), WHITE = () => paint('white', { color: '#e9e4d4', roughness: .85 }), STONE = () => paint('stone', { color: '#7d7f82', roughness: .85 });
const put = (o, g, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const e = new THREE.Mesh(g, m); e.position.set(x, y, z); e.rotation.set(rx, ry, rz); e.castShadow = e.receiveShadow = true; o.add(e); return e; };
const cyl = (r0, r1, h, n = 10) => new THREE.CylinderGeometry(r0, r1, h, n), box = (w, h, d) => new THREE.BoxGeometry(w, h, d), lathe = (p, n = 18) => new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), n);

// ------------------------------------------------------------------ woven things
function weave(kind) {
  const e = document.createElement('canvas'); e.width = e.height = 128; const g = e.getContext('2d'); if (kind === 'net') { g.strokeStyle = '#5b4a35'; g.lineWidth = 7; g.beginPath(); for (let i = -4; i < 9; i++) { g.moveTo(i * 32, 0); g.lineTo(i * 32 + 128, 128); g.moveTo(i * 32, 128); g.lineTo(i * 32 + 128, 0); } g.stroke(); } else { g.fillStyle = kind; g.fillRect(0, 0, 128, 128); g.fillStyle = 'rgba(240,232,212,.5)'; for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) g.fillRect(x * 32 + (y % 2 ? 22 : 6), y * 32 + 12, 5, 5); }
  const t = new THREE.CanvasTexture(e); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 5); t.anisotropy = 4; return t;
}
/** a piece of work pinched at its upper edge, falling on the knees and lying there. Origin: between finger and thumb of the left hand; x to the left, y up, z away from the body */
function work(kind) {
  const N = 14, M = 16, g = new THREE.PlaneGeometry(1, 1, N, M), p = g.attributes.position; for (let i = 0; i < p.count; i++) {
    const u = p.getX(i) + .5, v = .5 - p.getY(i), x = .05 - u * .30, pinch = Math.exp(-(((u - .17) / .10) ** 2)) + .7 * Math.exp(-(((u - .62) / .12) ** 2)), sag = .028 * (1 - Math.min(1, pinch)), l = v * .46, fall = Math.min(l, .17), lie = l - fall, wave = Math.sin(u * 19 + v * 2.2) * .012 * (.35 + v);
    p.setXYZ(i, x * (1 + .35 * v) - .02 * v, -sag * (1 - v) - fall * .985 - Math.max(0, lie - .10) * .55 + Math.abs(Math.sin(u * 13)) * .012 * Math.min(1, lie * 20), .018 + fall * .10 + lie * .80 + wave);
  } g.computeVertexNormals(); const o = new THREE.Group(); put(o, g, kind === 'net' ? paint('net', { map: weave('net'), alphaTest: .5, side: THREE.DoubleSide, roughness: .9 }) : paint('work_' + kind, { map: weave(kind), side: THREE.DoubleSide, roughness: .95 })); return o;
}

// ------------------------------------------------------------------ tools
const TOOLS = {
  needle_h() { const o = new THREE.Group(); put(o, cyl(.0011, .0014, .055, 5), STEEL(), .004, .012, .088, Math.PI / 2 - .25); const t = put(o, cyl(.0011, .0011, 1, 4), WHITE()); t.name = 'thread'; return o; },
  cloth_h: () => work('#2f4468'), kimono_h: () => work('#8a3038'), net_h: () => work('net'),
  /** nakiri: square blade, edge towards +z */
  knife_h() { const o = new THREE.Group(); put(o, cyl(.0125, .0135, .125, 8), PALE(), 0, .0, 0); put(o, cyl(.0145, .0145, .016, 8), DARK(), 0, .066, 0); const s = new THREE.Shape(); s.moveTo(-.010, .072); s.lineTo(.004, .082); s.lineTo(.040, .092); s.lineTo(.044, .238); s.quadraticCurveTo(.02, .252, -.010, .238); const g = new THREE.ExtrudeGeometry(s, { depth: .0022, bevelEnabled: false }); g.rotateY(-Math.PI / 2); g.translate(.0011, 0, 0); put(o, g, STEEL()); return o; },
  /** kai: the long paddle of brewers and dyers. The right hand is near the top, the left one .27 below */
  paddle_h() { const o = new THREE.Group(); put(o, cyl(.0145, .016, 1.42, 9), PALE(), 0, -.42, 0); const e = put(o, box(.15, .20, .020), PALE(), 0, -1.09, 0); e.name = 'blade'; return o; },
  /** ushirode kyusu: the ear of the pot in the fist, the body beyond the knuckles, the spout away from the hand */
  teapot_h() {
    const o = new THREE.Group(), P = CLAY(), g = lathe([[.001, -.052], [.036, -.052], [.040, -.048], [.060, -.026], [.067, .002], [.058, .026], [.036, .040], [.034, .044]], 20), z = .108; put(o, g, P, 0, 0, z); put(o, lathe([[.037, .040], [.034, .049], [.012, .056], [.008, .060], [.011, .068], [.001, .072]], 16), P, 0, 0, z); const e = new THREE.TorusGeometry(.036, .0072, 7, 14, Math.PI * 1.15); e.rotateZ(Math.PI * .425); e.rotateY(-Math.PI / 2); put(o, e, P, 0, .002, .043);
    const s = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(0, -.018, z + .055), V(0, -.004, z + .098), V(0, .044, z + .112)), 8, .0115, 8); put(o, s, P); return o;
  },
  chisel_h() { const o = new THREE.Group(); put(o, cyl(.010, .0125, .105, 8), PALE(), 0, .012, 0); put(o, cyl(.0095, .0105, .012, 8), STEEL(), 0, -.045, 0); put(o, box(.012, .085, .0045), STEEL(), 0, -.092, 0); return o; },
  /** a doll taking shape: head, shoulders, rough foot */
  block_h() { const o = new THREE.Group(), P = PALE(); put(o, lathe([[.001, -.058], [.027, -.058], [.029, -.050], [.026, -.012], [.020, .010], [.012, .018], [.019, .026], [.024, .042], [.018, .060], [.001, .066]], 7), P, -.022, 0, .034, .15); return o; },
};
export const HELD = { sew: ['needle_h', 'cloth_h'], cook_chop: ['knife_h'], stir_vat: ['paddle_h'], tea_pour: ['teapot_h'], carve: ['chisel_h', 'block_h'] };
/** what this person holds: a net at the nets, a red kimono for one in three */
export const heldBy = (n, clip) => { const l = HELD[clip]; return clip !== 'sew' ? l : [l[0], n.spot?.use === 'net' ? 'net_h' : n.i % 3 ? 'cloth_h' : 'kimono_h']; };
export const tool = name => TOOLS[name] ? once(lib, name, () => { const o = TOOLS[name](); o.name = name; return o; }) : null;
/** props of play_props that need another place in the left hand than a handle: a bowl stands on the palm, its rim level */
const FIT = { bowl_rice_a: o => { o.rotation.set(0, 0, Math.PI / 2); o.position.set(.010, 0, .004); }, bowl_noodles_a: o => { o.rotation.set(0, 0, Math.PI / 2); o.position.set(.010, 0, .004); } };
export function fit(o, name) { const f = FIT[name]; if (!f) return o; const h = new THREE.Group(), e = o; h.name = name; f(e); h.add(e); return h; }

const palm = (B, s, out) => { if (s === 'R') return out.setFromMatrixPosition(B.weapon_R.matrixWorld); return B.hand_L.localToWorld(out.set(0, .075, .026)); };
/** places an object of the hand at a point of the world, turned like the body */
function upright(o, body, p, tip = 0) { const k = o.parent; k.updateWorldMatrix(true, false); const s = V().setFromMatrixScale(k.matrixWorld).x; o.position.copy(k.worldToLocal(c.copy(p))); k.getWorldQuaternion(q).invert(); body.getWorldQuaternion(r); o.quaternion.copy(q).multiply(r); if (tip) o.rotateX(tip); o.updateMatrixWorld(true); return s; }
const LATE = {
  /** a cup or a soup bowl between the two palms, level, tipped when it is at the mouth */
  bowl_soup_a(o, act) { const B = act.bones; palm(B, 'R', a); palm(B, 'L', b); a.lerp(b, .5); b.setFromMatrixPosition(B.head.matrixWorld); const s = act.spec.scale ?? 1, near = 1 - Math.min(1, Math.max(0, (b.y + .02 * s - a.y - .02) / (.16 * s))); a.y -= .030 * s; upright(o, act.root, a, -near * .75); },
  cloth_h(o, act) { palm(act.bones, 'L', a); act.root.getWorldQuaternion(r); a.add(b.set(-.035, .012, .012).applyQuaternion(r)); upright(o, act.root, a); },
  /** the thread from the eye of the needle to the seam */
  needle_h(o, act, all) { const t = o.children.find(e => e.name === 'thread'), w = all[1]; if (!t || !w) return; w.updateWorldMatrix(true, false); a.set(-.03, -.004, .02).applyMatrix4(w.matrixWorld); o.updateWorldMatrix(true, false); o.worldToLocal(a); b.set(.004, .006, .062); const l = Math.max(.01, a.distanceTo(b)); t.position.copy(a).add(b).multiplyScalar(.5); t.quaternion.setFromUnitVectors(c.set(0, 1, 0), b.sub(a).divideScalar(l)); t.scale.set(1, l, 1); t.updateMatrixWorld(true); },
};
LATE.kimono_h = LATE.net_h = LATE.cloth_h;
/** after the skeleton of the frame: the things that hang, lie between two hands or join them */
export function late(things, act) { if (things) for (let i = things.length - 1; i >= 0; i--) LATE[things[i].name]?.(things[i], act, things); }

// ------------------------------------------------------------------ what stands before the worker
const SETS = {
  /** the axe of 'chop' ends .84 m in front, on a log of .30 standing on a block of .43 */
  chop(G, P) {
    const o = new THREE.Group(), src = P?.getObjectByName('log_a'), half = P?.getObjectByName('log_half_a'); put(o, cyl(.225, .245, .62, 16), DARK(), 0, .12, .84); put(o, cyl(.218, .222, .012, 16), PALE(), 0, .428, .84); const dress = e => { const k = e.clone(); k.traverse(x => { if (x.isMesh) { x.material = actorMaterial(x.material); x.castShadow = x.receiveShadow = true; } }); k.scale.y = .30 / .36; return k; };
    o.log = src ? dress(src) : put(new THREE.Group(), cyl(.075, .078, .30, 10), WOOD(), 0, .15, 0).parent; o.log.position.set(0, .434, .84); o.add(o.log); o.halves = half ? [1, -1].map(s => { const k = dress(half); k.rotation.y = s > 0 ? 0 : Math.PI; k.userData.s = s; o.add(k); return k; }) : [];
    for (const [x, z, ry] of [[.42, .72, .6], [.48, .98, 2.1], [-.46, 1.02, 1.2], [.40, 1.22, .1]]) if (half) { const k = dress(half); k.rotation.set(Math.PI / 2, 0, ry); k.position.set(x, .05, z); o.add(k); }
    /** t: seconds into the stroke; the log flies apart at .667 */
    o.step = t => { const k = Math.max(0, t - .667), split = t >= .667; o.log.visible = !split; for (const h of o.halves) { h.visible = split; const e = Math.min(1, k / .42), s = h.userData.s; h.position.set(s * (.02 + .30 * e), Math.max(.045, .434 + .55 * k * 1.4 - 4.6 * k * k), .84); h.rotation.z = -s * Math.min(1.5, e * 1.7); } }; return o;
  },
  /** a board with a radish on it, where the knife of 'cook_chop' comes down; h: height of the counter above the feet, null = none: a block on four legs */
  cook_chop(G, P, h) { const o = new THREE.Group(), y = .80; if (h === null) { put(o, box(.44, .085, .28), PALE(), 0, y - .0185, .42); for (const x of [-.18, .18]) for (const z of [.31, .53]) put(o, box(.045, .74, .045), WOOD(), x, .37, z); put(o, box(.36, .03, .03), WOOD(), 0, .2, .53); } else put(o, box(.36, .024 + y - h, .23), PALE(), 0, (h + y + .024) / 2, .42); const d = put(o, cyl(.021, .026, .20, 12), WHITE(), .085, y + .046, .43, 0, 0, Math.PI / 2 + .04); d.name = 'radish'; for (let i = 0; i < 5; i++) put(o, cyl(.024, .024, .006, 12), WHITE(), -.055 - .017 * i, y + .036, .425 + .005 * (i % 2), 0, 0, 1.15); return o; },
  /** the step a brewer stands on, two boards high */
  stir_vat() { const o = new THREE.Group(); put(o, box(.62, .05, .46), PALE(), 0, -.025, 0); for (const x of [-.27, .27]) put(o, box(.06, STEP - .05, .40), WOOD(), x, -.025 - STEP / 2, 0); put(o, box(.62, .05, .22), PALE(), 0, -STEP * .52, -.33); for (const x of [-.27, .27]) put(o, box(.06, STEP * .48 - .05, .18), WOOD(), x, -STEP * .76, -.33); return o; },
};
/** the bowl on the wheel, wet and turning, over the one that belongs to the room */
SETS.potter_wheel = () => {
  const o = new THREE.Group(), w = o.turn = new THREE.Group(), m = paint('slip', { color: '#8f6250', roughness: .38, vertexColors: true }), shape = (p, e) => { const g = lathe(p, 40), P = g.attributes.position, C = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), y = P.getY(i), r = Math.hypot(x, z), t = Math.atan2(z, x), k = 1 + e * Math.sin(t + y * 26) / Math.max(r, .05); P.setX(i, x * k); P.setZ(i, z * k); const v = .84 + .16 * Math.sin(t * 2 + y * 60) + (Math.abs(t - .8) < .22 ? .28 : 0); C.set([v, v, v], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeVertexNormals(); return put(w, g, m); };
  shape([[.104, .402], [.090, .430], [.098, .446], [.106, .461], [.121, .480], [.127, .490], [.151, .522], [.158, .540], [.166, .562], [.156, .570], [.141, .560], [.116, .502], [.001, .474]], .0016); shape([[.182, .384], [.182, .403], [.001, .4035]], 0); w.position.z = WHEEL; o.add(w); o.step = t => { w.rotation.y = t * 1.875 * Math.PI * 2; }; return o;
};
/** the potter sits on the middle of his box, the wheel between his knees */
export const WHEEL = .43, SEAT = .27;
/** how high the step of a vat is, and how far behind the place at its foot */
export const STEP = .5, BACK = .27;
const SOLID = { terrain: false };
/** where a worker stands: at a vat that is higher than his chest he goes up on a step, away from the staves */
export function stance(s, clip, to, W) { if (s.kind === 'bed' && /^sleep|^nap/.test(clip)) to.y += bedOf(W, s).lift; s.tall = clip === 'stir_vat' && s.use === 'vat' && /^storehouse/.test(s.house?.obj.name ?? ''); if (s.tall) { to.x -= Math.sin(s.ry) * BACK; to.z -= Math.cos(s.ry) * BACK; to.y += STEP; } if (clip === 'potter_wheel' && s.use === 'wheel') { to.x += Math.sin(s.ry) * SEAT; to.z += Math.cos(s.ry) * SEAT; to.y = s.pos.y; } return to; }
/** height of the worktop .42 m in front, or null */
function top(W, p, ry) { const h = W.col.raycast(V(p.x + Math.sin(ry) * .42, p.y + 1.25, p.z + Math.cos(ry) * .42), V(0, -1, 0), 1, SOLID); return h ? 1.25 - h.distance : null; }
/** each frame a worker is drawn; on = false takes it away */
export function stage(n, on = true) {
  let k = on && n.mode === 'at' && n.spot && SETS[n.clip] ? n.clip : null; if (k === 'stir_vat' && !n.spot.tall || k === 'chop' && n.inside) k = null; const S = n.set; if (S && (S.kind !== k || S.at !== n.spot)) { S.o?.removeFromParent(); n.set = null; } if (!k) return;
  if (!n.set) n.set = { kind: k, at: n.spot, o: null, wait: 0 }; const e = n.set;
  if (!e.o) {
    if (e.wait-- > 0) return; const G = n.G, ry = n.spot.ry ?? n.yaw, p = n.slide?.q ?? n.pos; let h = 0; if (k === 'cook_chop') { h = top(G.world, p, ry); if (h === null || h < .1) { const it = G.world.interiors?.list.find(q => q.obj === n.spot.house?.obj); ray.set(V(p.x + Math.sin(ry) * .42, p.y + 1.25, p.z + Math.cos(ry) * .42), down); ray.far = 1.15; if (!it || ray.intersectObject(it.group, true)[0]) { e.wait = 400; return; } h = null; } else if (h < .60 || h > .82) { e.wait = 40; return; } }
    const o = e.o = SETS[k](G, n.L.propSrc, h); o.position.copy(p); o.rotation.y = ry; o.name = 'set_' + k; if (k === 'chop') o.position.y = Math.max(p.y - .12, Math.min(p.y + .06, G.world.height(p.x + Math.sin(ry) * .84, p.z + Math.cos(ry) * .84))); G.scene.add(o); o.updateMatrixWorld(true);
  }
  if (e.o.step) { const A = n.actor.anim; e.o.step(A.current === k ? A.top()?.t ?? 0 : 0); e.o.updateMatrixWorld(true); }
}

// ------------------------------------------------------------------ the quilt
const INK = ['#2c3a57', '#6b2f33', '#3f5140', '#6d5a34', '#4a3a55'], own = new Map();
function cotton(i) {
  const e = document.createElement('canvas'); e.width = e.height = 128; const g = e.getContext('2d'); g.fillStyle = INK[i]; g.fillRect(0, 0, 128, 128); g.strokeStyle = 'rgba(232,224,204,.42)'; g.lineWidth = 2.2;
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const u = x * 32 + 16, v = y * 32 + 16; g.beginPath(); if (i % 2) g.arc(u, v, 9, 0, 7); else { g.moveTo(u - 8, v); g.lineTo(u + 8, v); g.moveTo(u, v - 8); g.lineTo(u, v + 8); } g.stroke(); }
  const t = new THREE.CanvasTexture(e); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 4); t.anisotropy = 4; return t;
}
// [from bone, to bone, radius at from, radius at to]
const BODY = [['chest', 'hips', .150, .135], ['upperarm_L', 'upperarm_R', .095, .095], ['upperarm_R', 'forearm_R', .075, .06], ['upperarm_L', 'forearm_L', .075, .06], ['hips', 'shin_L', .105, .070], ['hips', 'shin_R', .105, .070], ['shin_L', 'foot_L', .062, .055], ['shin_R', 'foot_R', .062, .055], ['foot_L', 'toe_L', .055, .05], ['foot_R', 'toe_R', .055, .05]], MOST = .45;
const beds = new WeakMap(), ray = new THREE.Raycaster(), down = V(0, -1, 0); ray.layers.enableAll();
/** what the room has at this bed: lift = the mattress lies that much above the anchor; pad = height of the bedding it is made with, which our quilt covers. One look per bed */
export function bedOf(W, s) {
  let e = beds.get(s); if (e) return e; const it = W.interiors?.list.find(q => q.obj === s.house?.obj); let y = null; if (it) for (const k of [.12, .42]) { ray.set(V(s.pos.x + Math.sin(s.ry) * k, s.pos.y + .5, s.pos.z + Math.cos(s.ry) * k), down); ray.far = .55; const h = ray.intersectObject(it.group, true)[0]; if (h) y = Math.max(y ?? -1, .5 - h.distance); }
  const lift = y > .155 && y < .26 ? .10 : 0; if (lift) s.ry += Math.PI;          /* the rooms of interiors_c: anchor on the boards, turned with its feet on the pillow */ e = { lift, pad: !it ? .11 : y === null || y < .015 || y > .26 ? .045 : y - lift + .035 }; beds.set(s, e); return e;
}
/** lays the quilt over a sleeper; what it hides of him is no longer drawn, so that no hem comes through */
export function tuck(n, size) { const s = n.spot, b = bedOf(n.W, s), e = quilt(n.G, n.i, n.actor.bones, s.pos.y + b.lift, size, b.pad); if (e) { n.cover = e; n.actor.wear(manners(n)); } return e; }
/** a padded quilt laid on the body: it rests on shoulder, hip and legs, dips between them and lies flat on the mattress all round. From the chin to beyond the feet */
export function quilt(G, i, bones, floor, size, pad = .045) {
  const at = n => V().setFromMatrixPosition(bones[n].matrixWorld), head = at('head'), hips = at('hips'), feet = at('foot_L').lerp(at('foot_R'), .5), d = hips.clone().sub(head).setY(0); if (d.lengthSq() < .01) return null; d.normalize(); const s = V(d.z, 0, -d.x), big = size > .85, w = big ? 1.22 : 1.0, l0 = .13 * size;
  const S = BODY.filter(e => bones[e[0]] && bones[e[1]]).map(([m, n, r0, r1]) => { const A = at(m), B = at(n), f = p => [p.clone().sub(head).dot(s), p.clone().sub(head).dot(d), p.y - floor]; return { a: f(A), b: f(B), r0: r0 * size, r1: r1 * size }; }), mid = (S[0].a[0] + S[0].b[0]) / 2 * .7, l = Math.max(.75, ...S.map(e => Math.max(e.a[1], e.b[1]))) + .20 - l0, N = 26, M = 34, H = new Float32Array((N + 1) * (M + 1));
  for (let j = 0; j <= M; j++) for (let k = 0; k <= N; k++) { const x = mid + (k / N - .5) * w, z = l0 + j / M * l; const ux = Math.abs(k / N * 2 - 1), cut = q => 1 - q * q * (3 - 2 * q); let h = pad * cut(Math.min(1, Math.max(0, (ux - .80) / .2))) * cut(Math.min(1, Math.max(0, (j / M - .90) / .1))) * (.7 + .3 * Math.min(1, j / 4)); for (const { a: A, b: B, r0, r1 } of S) { const ex = B[0] - A[0], ez = B[1] - A[1], t = Math.min(1, Math.max(0, ((x - A[0]) * ex + (z - A[1]) * ez) / (ex * ex + ez * ez + 1e-6))), rr = r0 + (r1 - r0) * t, y = Math.min(MOST - .03, A[2] + (B[2] - A[2]) * t + rr * .92 + .012), e = Math.hypot(x - A[0] - ex * t, z - A[1] - ez * t), o = Math.max(0, e - rr * .55) / (rr * .45 + y * .62), v = o >= 1 ? 0 : y * (1 - o * o * (3 - 2 * o)); h = Math.max(h, v); } H[j * (N + 1) + k] = h; }
  /* wider by a cell first, then smoothed: the cloth never sinks into the body */ { const O = H.slice(); for (let j = 0; j <= M; j++) for (let k = 0; k <= N; k++) for (const [y, x] of [[0, 1], [0, -1], [1, 0], [-1, 0]]) { const J = j + y, K = k + x; if (J >= 0 && J <= M && K >= 0 && K <= N) H[j * (N + 1) + k] = Math.max(H[j * (N + 1) + k], O[J * (N + 1) + K]); } }
  for (let n = 0; n < 2; n++) { const O = H.slice(); for (let j = 0; j <= M; j++) for (let k = 0; k <= N; k++) { let t = 0, e = 0; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { const J = j + y, K = k + x; if (J < 0 || J > M || K < 0 || K > N) continue; const v = (2 - Math.abs(x)) * (2 - Math.abs(y)); t += O[J * (N + 1) + K] * v; e += v; } H[j * (N + 1) + k] = t / e; } }
  const g = new THREE.PlaneGeometry(w, l, N, M); g.rotateX(-Math.PI / 2); const p = g.attributes.position; for (let j = 0; j <= M; j++) for (let k = 0; k <= N; k++) { const n = j * (N + 1) + k, u = k / N * 2 - 1, v = j / M, z = j ? l0 + v * l : l0 + .6 * l / M, h = j ? H[n] : 0, edge = Math.min(1, (1 - Math.abs(u)) * 9, (1 - v) * 12), puff = .030 * Math.abs(Math.sin((u * 2.5 + .5) * Math.PI) * Math.sin(v * 5 * Math.PI)) ** .5; p.setXYZ(n, mid + u * w / 2 + Math.sin(v * 9 + i) * .012 * Math.abs(u), h * Math.min(1, .35 + .65 * edge) + (.014 + puff * .55 + Math.sin(u * 8 + v * 13 + i) * .006) * edge + .008, z); }
  g.computeVertexNormals(); own.get(i)?.dispose(); own.set(i, g);
  const e = new THREE.Mesh(g, once(mats, 'quilt' + i % 5, () => actorMaterial(Object.assign(new THREE.MeshStandardMaterial({ map: cotton(i % 5), roughness: .95, side: THREE.DoubleSide }), { name: 'quilt_' + i % 5 }), { skinned: false }))); e.position.copy(head).setY(floor); m4.makeBasis(s, V(0, 1, 0), d); e.quaternion.setFromRotationMatrix(m4); e.castShadow = e.receiveShadow = true; e.name = 'quilt'; G.scene.add(e); e.updateMatrixWorld(true); return e;
}

// ------------------------------------------------------------------ shoes left at the step, hats on the peg
/** islands of the footwear in one part of the kit: 1 = sandal or strap (taken off), 2 = straw boot (worn by those who have no sock under it: dyed like leggings) */
function footwear(mesh) {
  const k = mesh.geometry; if (k.userData.feet) return k.userData.feet; const P = k.attributes.position, I = k.index, n = P.count, up = new Uint32Array(n), f = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }; for (let i = 0; i < n; i++) up[i] = i; for (let i = 0; i < I.count; i += 3) { const x = f(I.getX(i)); up[f(I.getX(i + 1))] = x; up[f(I.getX(i + 2))] = x; }
  const B = new Map(); for (let i = 0; i < n; i++) { const r = f(i), x = Math.abs(P.getX(i)) * 4, y = P.getY(i) * 4, z = P.getZ(i) * 4; let e = B.get(r); if (!e) B.set(r, e = [9, -9, 0, 9, -9]); e[0] = Math.min(e[0], y); e[1] = Math.max(e[1], y); e[2] = Math.max(e[2], x); e[3] = Math.min(e[3], z); e[4] = Math.max(e[4], z); }
  const out = new Uint8Array(n), boots = [...B.values()].some(e => e[0] < .012 && e[1] > .30 && e[1] < .35 && e[2] < .2); for (let i = 0; i < n; i++) { const e = B.get(f(i)); if (e[2] > .2 || e[4] > .25 || e[3] < -.14) continue; if (boots) { if (e[1] < .36) out[i] = 2; } else if (e[1] < .032 || (e[1] < .112 && e[0] > .012)) out[i] = 1; } return k.userData.feet = out;
}
/** bones that lie under the quilt; on the back, the left hand rests on the belly as well */
const UNDER = /^(hips|spine|thigh|shin|foot|toe|coat|saya)/, BELLY = /^(hips|spine|thigh|shin|foot|toe|coat|saya|(upperarm|forearm|hand|fingers\d|thumb)_L)/;
/** L: the meshes of the kit in the order in which their vertices were joined, each with userData.part ; g: the joined geometry. Shares all its attributes, only the list of triangles is its own */
export function bare(g, L, { hat = true, shoes = true, abed = 0 }) {
  const key = 'bare' + +hat + +shoes + +abed, u = g.userData; if (hat && shoes && !abed) return g; if (u[key]) return u[key]; const n = g.attributes.position.count, cut = new Uint8Array(n); let at = 0, dye = false; for (const m of L) { const c = m.geometry.attributes.position.count, part = m.userData.part; if (!hat && /^hat_/.test(part)) cut.fill(1, at, at + c); else if (!shoes && /^out_/.test(part) && !/^skin/.test(m.material.name)) { const F = footwear(m); for (let i = 0; i < c; i++) { cut[at + i] = F[i]; dye ||= F[i] === 2; } }
    if (abed && /^(out_|add_|hands)/.test(part)) { const A = m.geometry.attributes, N = m.skeleton?.bones.map(b => b.name) ?? []; for (let i = 0; i < c; i++) { let low = 0; for (let b = 0; b < 4; b++) if ((abed > 1 ? BELLY : UNDER).test(N[A.skinIndex.getComponent(i, b)] ?? '')) low += A.skinWeight.getComponent(i, b); if (low > .4 || (A.position.getY(i) * 4 < 1.30 && !/arm|hand|finger|thumb/.test(N[A.skinIndex.getX(i)] ?? ''))) cut[at + i] = 1; } }
    at += c; }
  const I = g.index.array, o = new I.constructor(I.length), h = new THREE.BufferGeometry(); let k = 0; for (const [n, A] of Object.entries(g.attributes)) h.setAttribute(n, A); const run = (s, c) => { const k0 = k; for (let i = s; i < s + c; i += 3) if (cut[I[i]] !== 1) { o[k++] = I[i]; o[k++] = I[i + 1]; o[k++] = I[i + 2]; } return [k0, k - k0]; }; if (g.groups.length) for (const e of g.groups) h.addGroup(...run(e.start, e.count), e.materialIndex); else run(0, I.length);
  if (dye) { const C = g.attributes.color, d = C.clone(); for (let i = 0; i < n; i++) if (cut[i] === 2) d.setXYZ(i, C.getX(i) * .20, C.getY(i) * .30, C.getZ(i) * .95); h.setAttribute('color', d); }
  h.setIndex(new THREE.BufferAttribute(o.slice(0, k), 1)); h.boundingSphere = g.boundingSphere; h.boundingBox = g.boundingBox; return u[key] = h;
}
/** the hat comes off under a roof (a guard on his feet keeps his), a cloth round the head only for the night; shoes stay on the earth floor: `raised` = the floor under him lies above the ground floor of the house */
export function manners(n) { const h = n.spec?.hat ?? n.actor?.spec.hat ?? '', brim = /kasa|suge|jingasa|hood/.test(h), lie = n.posture(n.clip) === 'lie' && n.mode === 'at', o = n.inside ? n.W.roomAt(c.copy(n.pos).setY(n.pos.y + .8))?.obj : null; return { abed: n.cover ? n.clip === 'sleep_back' ? 2 : 1 : 0, hat: !h || !(lie || (o && brim && !(n.guard && !n.low))), shoes: !(o && (lie || n.pos.y - o.pos.y > .42) && !n.spot?.tall) }; }

/** frees the variants of a joined geometry together with it */
export const forget = g => { for (const v of Object.values(g.userData)) if (v?.isBufferGeometry) v.dispose(); g.dispose(); };

// ------------------------------------------------------------------ a bed keeps its place on the floor
/** o lies on the 1.0 x 2.0 m of a bed, or a knee's breadth beside it */
export const onBed = (bed, o) => { const x = o.pos.x - bed.pos.x, z = o.pos.z - bed.pos.z, s = Math.sin(bed.ry), k = Math.cos(bed.ry); return Math.abs(o.pos.y - bed.pos.y) < 1 && Math.abs(x * k - z * s) < .64 && Math.abs(x * s + z * k) < 1.14; };
