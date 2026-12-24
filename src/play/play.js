// What the hero can do with the world (docs/ACTS.md). This file is the common ground of all acts: props, sounds, small bodies, things that swing, moving lights, gestures whose hands really touch, activities, "until dawn", saving.
//
// Modules (react cut bits hands games rest world services) export create(play) -> { update(dt), dawn(), save(), load(d) }. One that throws three times is switched off, the others go on.
// Targets are plain targets of ui/interact.js (play.target); what is missing (asset, clip, place) is skipped without a word.
//   play.hand      null | { kind, obj, home, left ... } (hand.js)          play.activity  the act that owns the keys, or null
//   events sent    act { id, step, pos, tone, data }   sound { name, pos, gain, rate }   and hit, splash, lamp, bell when they are true
// Order: update() runs before the player (keys can be taken away), late() after him, just before the picture is drawn (hands on things, two-handed loads).
import * as THREE from 'three';
import { loadModel } from '../core/world.js';
import { gameMaterial, actorMaterial, U } from '../render/materials.js';
import { addClips } from '../player/actor.js';
import { Collision } from '../core/collision.js';
import { Pool } from '../core/instances.js';
import { Bodies } from './body.js';
import { Hand } from './hand.js';
import { V, Q, clamp, damp, wrap, flat, yawTo, at, nameOf, sm, Grid } from './util.js';
import { create as react } from './react.js';
import { create as cut } from './cut.js';
import { create as bits } from './bits.js';
import { create as hands } from './hands.js';
import { create as games } from './games.js';
import { create as calm } from './calm.js';
import { create as rest } from './rest.js';
import { create as world } from './world.js';
import { create as services } from './services.js';

const MODULES = { react, cut, bits, hands, games, calm, rest, world, services }, FILES = ['play_props', 'props_b', 'props', 'figures'];
/** until the audio owner has these sounds, the nearest one of the bank plays: [name, gain, rate] */
const STAND_IN = { leaves_brush: ['cloth', .5], noren: ['cloth', .6], ice_crack: ['hit_wood', .35, 1.9], ice_break: ['chime', .4, .7], wood_knock: ['door_knock', .6], paper_rustle: ['ui_paper', .6], paper_poke: ['ui_paper', .5, 1.5], paper_tear: ['ui_paper', .9, 1.2], paper_unfold: ['ui_paper', .7], bamboo_cut: ['hit_wood', .8, 1.35], bamboo_fall: ['bamboo', 1], wood_break: ['hit_wood', 1.1, .8], logs_fall: ['hit_wood', 1.2, .6], jar_break: ['cup', 1.3, .7], barrel_roll: ['hit_wood', .35, .6], rope_snap: ['swing', .8, .7], hay_burst: ['hit_straw', .9], snow_scoop: ['step_snow', .9, .9], snow_pat: ['step_snow', .7, 1.1], snow_roll: ['step_snow', .8, .7], throw: ['swing', .45, .9], snow_hit: ['snow_lump', .7, 1.3], lantern_creak: ['creak', .25, 1.4], oar_creak: ['creak', .5, .9], bow_draw: ['creak', .45, 1.2], well_rope: ['creak', .7], fire_catch: ['lamp_on', 1], fire_hiss: ['splash_small', .9, 1.6], water_fill: ['splash_small', .8, .8], water_pour: ['splash_small', 1, .7], bath_in: ['splash_small', 1, .6], water_drip: ['splash_small', .25, 1.7], oar_water: ['splash_small', .5, .8], umbrella_open: ['cloth', 1, 1.2], axe_split: ['hit_wood', 1, 1.2], axe_stuck: ['hit_wood', .8, .7], wood_put: ['door_knock', .5, .8], hull_knock: ['door_knock', .6, .7], reel_line: ['creak', .2, 1.9], line_sing: ['chime', .12, 1.8], float_plop: ['koi', .6], bow_loose: ['swing', .7, 1.3], arrow_hit: ['hit_straw', .9, 1.2], mochi_hit: ['hit_straw', .9, .7], mochi_wet: ['hit_straw', .4, 1.5], voice_hai: ['grunt', .7, 1.2], skip_1: ['koi', .55, 1.4], flute_note: ['chime', .3, .5], flute_breath: ['cloth', .15, .6], brush: ['cloth', .25, 1.6], sticks_shake: ['bamboo', .5, 1.5], ladle: ['cup', .4], bowl_down: ['cup', .6], slurp: ['sip', 1], futon_rustle: ['cloth', .8, .8], grain: ['hit_straw', .35, 1.5], chest_open: ['door_slide', .6, .8], drawer: ['door_slide', .5, 1.2], bite: ['step_snow', .4, 1.6], whistle: ['chime', .3, 1.6] };
const m4 = new THREE.Matrix4(), v1 = V(), v2 = V(), v3 = V(), v4 = V(), q1 = Q(), q2 = Q(), q3 = Q(), ZERO = new Float32Array(16), UPV = V(0, 1, 0);

export class Play {
  constructor(G, X) {
    Object.assign(this, { G, X, W: G.world, P: G.player, time: 0, mods: {}, props: {}, activity: null, timers: [], reverts: [], swings: new Map(), lights: [], ik: null, slowT: 0, ms: 0, data: null, taken: [], prompts: null, frameId: -1 });
    this.bodies = new Bodies(this); this.hands = new Hand(this); this.pools = new Map(this.W.pools.map(p => [p.name, p])); this.byName = new Map(); for (const o of this.W.objects) { const l = this.byName.get(o.name); if (l) l.push(o); else this.byName.set(o.name, [o]); }
  }
  get hand() { return this.hands.item; }
  async init() {
    const { G, P } = this, files = await Promise.all(FILES.map(loadModel)); for (const f of files) for (const o of f?.scene.children ?? []) { const n = nameOf(o); if (!/_(lod\d|col)$/.test(n)) this.props[n] ??= o; }
    if (P?.actor) { await addClips(P.actor, 'anims_acts').catch(() => {}); this.sockets(); } this.lamps();
    const E = G.events; E.on('hurt', () => this.alarm('hurt')); E.on('death', () => this.alarm('death')); E.on('combat', d => { this.tension = !!d.on; if (d.on) this.alarm('combat'); }); E.on('dawn', () => { for (const r of this.reverts) r.due = true; for (const k in this.mods) this.safe(k, m => m.dawn?.()); }); E.on('state', ({ to }) => { if (to === 'title') { this.alarm('title'); } });
    // the blade of the hero, once per cut, in the middle of its sweep
    E.on('swing', e => { if (e.who !== P) return; this.after(e.heavy ? .1 : .07, () => { const b = { pos: P.pos.clone(), yaw: P.yaw, heavy: !!e.heavy, n: e.n }; for (const k in this.mods) this.safe(k, m => m.blade?.(b)); }); });
    const late = new THREE.Object3D(); late.name = 'play_late'; late.updateMatrixWorld = () => this.late(); G.scene.add(late); G.scene.children.unshift(G.scene.children.pop());   // first in line: before the hero
    this.data = this.fresh(G.ui?.save?.data?.play); for (const k in MODULES) try { this.mods[k] = MODULES[k](this) ?? {}; } catch (e) { console.error(`[play ${k}]`, e); } this.load(); return this;
  }
  fresh(d) { return { v: 1, day: 0, lantern: null, paths: [], hearths: [], troughs: [], jizo: [], fish: [], arc: 0, skip: 0, snowmen: [], ema: [], oracle: null, bell: 0, dog: 0, boats: [], letters: [], chimes: { found: [], hung: [] }, bridge: false, services: {}, meal: null, verbs: {}, ...d }; }
  load() { for (const k in this.mods) this.safe(k, m => m.load?.(this.data)); }
  /** called by ui/save.js: what is worth keeping */
  store() { for (const k in this.mods) this.safe(k, m => m.save?.(this.data)); return this.data; }
  /** a new journey */
  reset() { this.data = this.fresh(); this.alarm('title'); for (const k in this.mods) this.safe(k, m => (m.reset ?? m.load)?.(this.data)); }
  safe(k, f) { const m = this.mods[k]; if (!m || m.off) return; try { return f(m); } catch (e) { m.errors = (m.errors ?? 0) + 1; if (m.errors < 4) console.error(`[play ${k}]`, e); if (m.errors > 2) m.off = true; } }

  // ------------------------------------------------------------------ words, sounds, events
  emit(n, d) { this.G.events.emit(n, d); }
  say(text, time) { this.X.say(text, time); }
  sound(name, pos = null, gain = 1, rate = 1) { this.emit('sound', { name, pos: pos?.clone?.() ?? pos, gain, rate }); if (this.G.events.map?.get?.('sound')?.size) return; const s = this.G.audio?.has?.(name) ? [name, 1] : STAND_IN[name] ?? [name, 1]; this.G.audio?.play?.(s[0], { pos, gain: gain * (s[1] ?? 1), rate: rate * (s[2] ?? 1) }); }
  tell(id, step, tone = 'play', pos = this.P.pos, data = undefined, npc = undefined) { (this.told ??= new Map()).set(id, step); this.emit('act', { id, step, pos: pos.clone(), tone, npc, data }); }
  after(t, fn) { this.timers.push({ t: this.time + t, fn }); }
  noise(pos, r) { this.G.combat?.noise?.(pos, r); }
  get fx() { return this.G.combat?.fx; } get air() { return this.G.life?.ambient; }
  puff(pos, k = 1) { this.air?.brush?.(pos, .35 * k, k); if (!this.air) this.fx?.snow?.(pos, 5, .2 * k); }
  stamp(p, w, l = w, yaw = 0, kind = 1, s = .8) { if (Math.abs(p.y - this.W.height(p.x, p.z)) < .5) this.G.render?.trails?.stamp?.(p.x, p.z, yaw, w, l, kind, s); }
  /** droplets, steam, sparks from the pools of the ambient air: kind 1 = powder or steam, 2 = lump, 3 = glitter */
  mist(pos, n = 8, k = 1, up = .6) { const a = this.air?.air; if (!a?.ok) return; for (let i = 0; i < n; i++) a.emit(v1.set(pos.x + (Math.random() - .5) * .3 * k, pos.y + Math.random() * .1, pos.z + (Math.random() - .5) * .3 * k), v2.set((Math.random() - .5) * .3, up * (.5 + Math.random() * .7), (Math.random() - .5) * .3), 0, 1.2 + Math.random() * 1.2, .06 * k, .3 * k, .4, i * .03); }
  today() { return this.G.sky?.day ?? 1; } hour() { return this.G.sky?.hours ?? 12; }
  seen(p, r = 0) { const c = this.G.camera, e = c.matrixWorld.elements, dx = p.x - e[12], dy = p.y - e[13], dz = p.z - e[14], l = Math.hypot(dx, dy, dz) || 1; return l - r < 4 || -(e[8] * dx + e[9] * dy + e[10] * dz) / l > .35; }
  /** undoes something at a later dawn, never under the eyes of the hero */
  until(pos, fn) { const r = { pos: pos.clone(), fn, due: false }; this.reverts.push(r); return r; }

  // ------------------------------------------------------------------ things
  has(name) { return !!this.props[name]; }
  /** a copy of an asset: { a Group with .parts by name }. held: material of characters, which snow never covers */
  make(name, held = false) {
    const src = this.props[name]; if (!src) return null; const o = src.clone(true); o.position.set(0, 0, 0); o.quaternion.identity(); o.parts = {}; const mt = held ? actorMaterial : gameMaterial;
    o.traverse(c => { const n = nameOf(c); if (c !== o && n && !(n in o.parts)) o.parts[n] = c; if (c.isMesh) { c.material = mt(c.material, { name: c.material.name }); c.castShadow = !/^(glow_|glass_)/.test(c.material.name); c.receiveShadow = true; } }); return o;
  }
  /** a plain colour in the light of the game */
  paint(hex, held = true) { return ((this.paints ??= {})[hex + '' + held] ??= gameMaterial(Object.assign(new THREE.MeshStandardMaterial({ color: hex }), { name: 'plain_' + hex.toString(16) }), { skinned: held })); }
  /** paper or fire that shines by itself: the glow of the world needs a strong lamp of the lamp map around it, a carried light is too weak for that */
  glow(name) { return ((this.glows ??= {})[name] ??= new THREE.ShaderMaterial({ name: 'play_glow', uniforms: { uNight: U.uNight, uFlick: U.uFlick ?? { value: 1 }, c: { value: new THREE.Color(...(/fire/.test(name) ? [3.6, 1.55, .38] : /red/.test(name) ? [1.9, .32, .12] : [1.22, .60, .22])) } }, vertexShader: 'varying vec3 n, v; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); n = normalMatrix * normal; v = -p.xyz; gl_Position = projectionMatrix * p; }', fragmentShader: 'uniform vec3 c; uniform float uNight, uFlick; varying vec3 n, v; void main() { float f = abs(dot(normalize(n), normalize(v))); gl_FragColor = vec4(c * (.5 + .5 * f) * mix(.75, 1., uNight) * mix(1., uFlick, .4), 1.); }' })); }
  /** hides the listed parts of a prop except those named after */
  only(o, ...names) { for (const n of names.shift()) if (o.parts[n]) o.parts[n].visible = names.includes(n); return o; }
  /** matrix of a node of an asset in the space of the asset */
  matrixIn(o, node, out = new THREE.Matrix4()) { out.identity(); for (let n = node; n && n !== o; n = n.parent) { n.updateMatrix(); out.premultiply(n.matrix); } return out; }
  put(o, pos, ry = 0) { this.G.scene.add(o); o.position.copy(pos); o.rotation.set(0, ry, 0); return o; }
  /** takes one instance out of its pool (and its collider), or brings it back */
  hide(o, collider = true) { if (o.gone) return; o.gone = true; const p = this.pools.get(o.name); if (p) { p.mat.set(ZERO, o.i * 16); o.sph = p.sph.slice(o.i * 4, o.i * 4 + 4); p.sph[o.i * 4 + 1] = -9999; } if (collider && o.collider) o.collider.enabled = false; const props = this.G.combat?.props, k = props?.findIndex(q => q.obj === o) ?? -1; if (k >= 0) o.combat = props.splice(k, 1)[0]; }
  show(o) { if (!o.gone) return; o.gone = false; const p = this.pools.get(o.name); if (p) { o.matrix.toArray(p.mat, o.i * 16); p.sph.set(o.sph, o.i * 4); } if (o.collider) o.collider.enabled = true; if (o.combat) { this.G.combat.props.push(o.combat); o.combat = null; } }
  /** the instance as real meshes that can be moved */
  live(o) { const g = new THREE.Group(); for (const p of this.W.lib[o.name].lods[0]) { const m = new THREE.Mesh(p.geometry, p.material); m.castShadow = p.shadow !== false; m.receiveShadow = true; g.add(m); } o.matrix.decompose(g.position, g.quaternion, g.scale); this.G.scene.add(g); return g; }
  /** many copies of one prop, culled like the rest of the world; they become objects of the world: { name, i, matrix, pos, ry, s } */
  scatter(name, list, range = 45) {
    const src = this.make(name); if (!src || !list.length) return []; src.updateMatrixWorld(true); const parts = []; src.traverse(o => { if (o.isMesh) parts.push({ geometry: o.geometry.clone().applyMatrix4(o.matrixWorld), material: o.material, shadow: false }); }); const id = 'play:' + name, objs = list.map(([pos, ry, s = 1], i) => ({ name: id, i, pos, ry, s, matrix: new THREE.Matrix4().compose(pos, Q().setFromAxisAngle(UPV, ry), V(s, s, s)), collider: null, doors: [] }));
    const p = new Pool(id, [parts], objs.map(o => o.matrix), [range], this.G.scene); this.W.pools.push(p); this.pools.set(id, p); return objs;
  }
  ground(p, up = .8, down = 3, filter = null) { return this.W.col.ground(p.x, p.y, p.z, up, down, { filter })?.point.y ?? this.W.height(p.x, p.z); }
  target(t) { return this.X.add(t); }
  untarget(t) { this.X.remove(t); }

  /** a free, flat place beside an object, found turning around it from angle a (0 = its front): { pos, yaw (looking away from it) } or null */
  beside(o, { a = 0, r = .5, far = 7, rad = .35, tall = 1.5, dy = .35, turn = 14, room = false } = {}) {
    const col = this.W.col, W = this.W; for (let i = 0; i < turn; i++) { const w = o.ry + a + (i % 2 ? -1 : 1) * Math.ceil(i / 2) * Math.PI * 2 / turn; for (let d = r; d < far; d += .3) { const p = at(o.pos, w, 0, d), g = col.ground(p.x, o.pos.y + .3, p.z, .5, 1.2); if (!g) continue; p.y = g.point.y; if (Math.abs(p.y - o.pos.y) > dy || g.normal.y < .9 || p.y < W.water + .12 || (!room && W.roomAt(V(p.x, p.y + .6, p.z)))) continue; if (col.capsule(V(p.x, p.y + rad + .08, p.z), rad, Math.max(.1, tall - rad)).length) continue; if (this.taken.some(t => flat(t, p) < rad + .35) || this.W.doors.some(q => flat(q.center, p) < 1.5)) continue; this.taken.push(p); return { pos: p, yaw: w }; } } return null;
  }
  /**
   * Where things of this name stand: those of the layout (their instance is hidden, the caller puts a live one there), else beside other things of the world.
   * by: [[asset, how many, options of beside]...], nearest to the start first. Gives [{ pos, ry, host }]
   */
  places(name, by = [], keep = false) {
    const l = this.byName.get(name); if (l?.length) return l.map(o => { if (!keep) this.hide(o); return { pos: o.pos.clone(), ry: o.ry, host: o, given: true }; }); const [x, , z] = this.W.layout.spawn, out = [];
    for (const [n, max = 1, o = {}] of by) { let k = 0; for (const h of [...(this.byName.get(n) ?? [])].sort((a, b) => Math.hypot(a.pos.x - x, a.pos.z - z) - Math.hypot(b.pos.x - x, b.pos.z - z))) { if (k >= max) break; if (o.near && !(this.byName.get(o.near) ?? []).some(q => flat(q.pos, h.pos) < (o.within ?? 30))) continue; const p = this.beside(h, o); if (p) { out.push({ pos: p.pos, ry: p.yaw, host: h }); k++; } } } return out;
  }
  /** anchors by their `use` */
  uses(...use) { return this.W.anchors.filter(a => use.includes(a.extras?.use)); }
  /** a prop that stays, with a collider: its _col shape, else its box */
  stand(name, pos, ry = 0) { const o = this.make(name); if (!o) return null; this.put(o, pos, ry); o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o), s = b.getSize(V()), c = b.getCenter(V()); const g = new THREE.BoxGeometry(s.x * .8, s.y * .9, s.z * .8).translate(c.x, b.min.y + s.y * .45, c.z); o.collider = this.W.col.add(Collision.shape([g]), new THREE.Matrix4(), { kind: name, ref: o, climb: false }); (this.far ??= []).push(o); return o; }
  key(o) { return `${o.name ?? o.kind}:${Math.round(o.pos.x)}:${Math.round(o.pos.z)}`; }
  /** a clip of the whole body away from the ground (bed, bath, boat): he follows its root from pos; on: { event: fn } */
  scene(clip, { pos = this.P.pos.clone(), yaw = this.P.yaw, on = {}, end = null } = {}) {
    const P = this.P, [d] = P.timing(clip), todo = (this.meta(clip).events ?? []).filter(e => on[e.name]).map(e => [e.t, on[e.name]]), f = V(Math.sin(yaw), 0, Math.cos(yaw)); if (!P.anim.has(clip)) { for (const e of todo) e[1](); end?.(); return; }
    P.startScript(d, (k, p) => { const r = P.rootAt(clip, k * d); p.copy(pos); if (r) { p.addScaledVector(f, r[0]); p.y += r[1]; } while (todo.length && k * d >= todo[0][0]) todo.shift()[1](); }, () => { P.pos.copy(P.pos); end?.(); }, { yaw, clip, state: 'rest', fade: .25 });
  }
  // the lens during an act. this.lens: what has been turned so far (yaw, pitch), the tween under way, fwd = where "forward" points for an act that steers
  turn(L, yaw, pitch, time = .5) { Object.assign(L, { dy: yaw, dp: pitch, k: 0, last: 0, time }); L.cam = this.P.camYaw; return this.lens = L; }
  /** goes to a free side of the hero, `off` degrees from his back and a little higher, so that he and pt (what his hands do) are both in the picture. follow: the act steers, the lens goes round with him. The mouse takes it back at once, unlook() gives it back */
  look(pt, { off = 52, follow = false } = {}) { const P = this.P, s = this.aside(typeof pt === 'function' ? pt() : pt, off), o = this.lens; return this.turn({ yaw: o?.yaw ?? 0, pitch: o?.pitch ?? 0, follow, fwd: o?.follow ? o.fwd : P.yaw, pt, off, hid: 0 }, wrap(P.yaw + Math.PI + s.side - P.camYaw), s.pitch - P.camPitch); }
  unlook(why = '') {
    const L = this.lens, P = this.P; if (!L || L.back) return; if (L.free || L.stay || /hurt|death|combat|title|alarm/.test(why)) { this.lens = null; return; }
    L.back = true; this.turn(L, L.follow ? wrap(P.yaw + Math.PI - P.camYaw) : -L.yaw, -L.pitch, .6);
  }
  /** where "forward" is for an act that reads the movement keys */
  heading() { const L = this.lens; return L?.follow && !L.free && !L.back ? L.fwd : this.P.camYaw + Math.PI; }
  stepLens(dt, I) {
    const L = this.lens, P = this.P; if (!L) return; const steer = Math.hypot(I.move.x, I.move.y) > .3;
    if (I.mx || I.my || Math.abs(wrap(P.camYaw - L.cam)) > .02 || P.lockTarget) { if (L.back || L.stay) { this.lens = null; return; } L.free = true; L.k = 1; }   // the hand on the mouse is right
    if (L.k < 1) { L.k = Math.min(1, L.k + dt / L.time); const e = L.k * L.k * (3 - 2 * L.k), d = e - L.last; L.last = e; if (L.back && steer) L.dy = 0; P.camYaw = wrap(P.camYaw + L.dy * d); P.camPitch += L.dp * d; L.yaw += L.dy * d; L.pitch += L.dp * d; } else if (L.back || L.stay) { this.lens = null; return; }
    if (L.follow && !L.free && !L.back && steer) { const d = wrap(P.yaw - L.fwd); if (Math.abs(d) < 1.9) { const r = clamp(d * .5, -.6, .6) * dt; L.fwd = wrap(L.fwd + r); P.camYaw = wrap(P.camYaw + r); } } L.cam = P.camYaw;
    if (L.follow && !L.free && !L.back && L.k >= 1 && (L.see = (L.see ?? 0) - dt) < 0) { L.see = .25; const c = this.G.camera.position, v = L.pt().sub(c), l = v.length(); if (l > 1 && this.W.col.raycast(c, v.divideScalar(l), l - .6)) { if (++L.hid > 1) this.look(L.pt, { off: L.off, follow: true }); } else L.hid = 0; }   // something came between: the other side
  }
  /** the best side for look(): room for the lens, hero and point in the frame, his body and other people not in the way */
  aside(p, off) {
    const P = this.P, col = this.W.col, th = Math.tan(.48), ta = th * this.G.camera.aspect, far = (P.room ? 1.93 : 2.3) * Math.min(1.2, P.camera?.zoom ?? 1), eye = V(P.pos.x, P.pos.y + 1.5, P.pos.z), chest = V(P.pos.x, P.pos.y + 1.15, P.pos.z), folk = (this.G.life?.npcs ?? []).filter(n => n.pos && flat(n.pos, P.pos) < 4 && Math.abs(n.pos.y - P.pos.y) < 2); let best = null;
    for (const deg of [off, off + 10, off - 10, 90, 115, 35]) for (const sg of [1, -1]) {
      const side = sg * deg * Math.PI / 180, y = P.yaw + Math.PI + side, sin = Math.sin(y), cos = Math.cos(y), r = V(cos, 0, -sin), h = col.raycast(eye, r, .76), e = eye.clone().addScaledVector(r, h ? Math.max(0, h.distance - .2) : .56);
      for (const pitch of [.2, .32, .46, .62]) {
        const c = Math.cos(pitch), s = Math.sin(pitch), b = V(sin * c, s, cos * c), up = V(-sin * s, c, -cos * s), w = col.raycast(e, b, far + .2), d = Math.min(far, (w?.distance ?? 9) - .2), lens = e.clone().addScaledVector(b, d), frame = (v, mx, my) => { const q = v.clone().sub(lens), z = -q.dot(b); return z < .3 ? 2 : Math.max(0, Math.abs(q.dot(r)) / (z * ta) - mx) + Math.max(0, Math.abs(q.dot(up)) / (z * th) - my); };
        const dx = p.x - lens.x, dz = p.z - lens.z, l2 = dx * dx + dz * dz || 1, miss = q => { const k = ((q.x - lens.x) * dx + (q.z - lens.z) * dz) / l2; return k < .05 || k > 1 ? 1 : Math.hypot(lens.x + dx * k - q.x, lens.z + dz * k - q.z); }, v = p.clone().sub(lens), l = v.length();
        let q = d * .8 - frame(p, .8, .5) * 3 - frame(chest, .85, .85) * 2 + Math.min(.45, miss(P.pos)) * 4 - Math.abs(deg - off) / 75 - Math.abs(pitch - .32) * .8 + (sg > 0 ? .2 : 0); if (l > .6 && col.raycast(lens, v.divideScalar(l), l - .5)) q -= 1.2; if (folk.some(n => miss(n.pos) < .42 || flat(n.pos, lens) < .5)) q -= 1; if (!best || q > best.q) best = { q, side, pitch };
      } } return best;
  }
  /** when a wall is close behind him, the lens turns in half a second to a side where it can see him */
  view() { const P = this.P, col = this.W.col, o = V(P.pos.x, P.pos.y + 1.5, P.pos.z), free = y => col.raycast(o, V(Math.sin(y), .1, Math.cos(y)), 3)?.distance ?? 3, y0 = P.camYaw; if (free(y0) > 1.9) return; let b = null; for (let i = 1; i < 14; i++) { const d = (i % 2 ? 1 : -1) * Math.ceil(i / 2) * .4, f = free(y0 + d) - Math.abs(d) * .25; if (!b || f > b[0]) b = [f, d]; } this.turn({ yaw: 0, pitch: 0, stay: true }, b[1], 0); }
  /**
   * Asks the nearest villager who has his hands free to come to `spot` { pos, yaw } (from: where he stops walking, the last step is a glide). The errand ends with free().
   * Gives { n, here, step(dt) -> false when he has something else on his mind, free() } or null
   */
  call(spot, from = spot.pos, far = 22) {
    const ok = n => n.pos && n.actor && n.detail && n.on !== false && !n.inside && !n.guard && !n.kid && n.age < 66 && !n.low && !n.asleep && !n.mood && !n.slide && !n.errand && n.mode !== 'rise' && !(n.talkT > 0) && !n.spot?.climb && !n.spot?.anchor && Math.abs(n.pos.y - spot.pos.y) < 2.5 && typeof n.fetch === 'function'; let n = null, bd = far; for (const q of this.G.life?.npcs ?? []) { if (!ok(q)) continue; const d = flat(q.pos, spot.pos); if (d < bd) { bd = d; n = q; } } if (!n) return null;
    n.fetch(from); const halt = () => { n.keep(); n.w.stop(); n.route = []; }, c = { n, here: false, t: 0, k: 0, a: null, free: () => { if (c.gone) return; c.gone = true; if (n.errand && !n.mood) halt(); n.wait = .5; n.dressT = 0; }, step: dt => {
      if (c.gone) return false; if (n.mood || n.talkT > 0 || !n.detail) { c.free(); return false; } c.t += dt; if (!c.a) { if (flat(n.pos, from) > .45 && n.errand) { if (c.t > 9) { c.free(); return false; } return true; } if (flat(n.pos, from) > 1) { c.free(); return false; } halt(); n.errand = true; c.a = n.pos.clone(); n.dress?.(null); n.props?.(null); n.actor.anim.play('idle', { fade: .25, loop: true }); }
      n.wait = .5; n.dressT = 1; n.w.want = spot.yaw; c.k = Math.min(1, c.k + dt / .6); const e = sm(0, 1, c.k); n.pos.x = c.a.x + (spot.pos.x - c.a.x) * e; n.pos.z = c.a.z + (spot.pos.z - c.a.z) * e; c.here = c.k >= 1; return true; } }; return c;
  }
  /** the end of scene() and ride(): on his feet at pos */
  upright(pos = null, yaw = null) { const P = this.P; P.endScript(); if (pos) P.pos.copy(pos); if (yaw !== null) P.yaw = yaw; P.vel.set(0, 0, 0); if (!P.dead) P.setState('ground'); }
  /** the sword and its sheath are laid aside */
  bare(on) { this.nude = on; const b = this.P.actor?.bones.saya; if (b) b.scale.setScalar(on ? .001 : 1); }

  // ------------------------------------------------------------------ what hangs or bends: one damped pendulum per instance, written into its pool
  /** o: object of the world; dir: world direction of the push; k: strength in rad/s; o2: { y (pivot above the origin), w (rad/s), c (damping), max } */
  swing(o, dir, k, { y = 0, w = 5, c = .7, max = .6 } = {}) {
    if (o.gone) return null; let s = this.swings.get(o); if (!s) { if (this.swings.size > 40) return null; const p = this.pools.get(o.name); if (!p) return null; s = { o, p, y: y * o.s, w, c, max, x: 0, z: 0, vx: 0, vz: 0, turn: 0 }; this.swings.set(o, s); }
    const l = Math.hypot(dir.x, dir.z) || 1; s.vx += dir.x / l * k; s.vz += dir.z / l * k; return s;
  }
  stepSwings(dt) {
    for (const [o, s] of this.swings) { const h = Math.min(dt, .033), w2 = s.w * s.w, e = Math.exp(-s.c * h), px = s.vx, pz = s.vz; s.vx = (s.vx - w2 * s.x * h) * e; s.vz = (s.vz - w2 * s.z * h) * e; s.x += s.vx * h; s.z += s.vz * h; const a = Math.hypot(s.x, s.z); if (a > s.max) { s.x *= s.max / a; s.z *= s.max / a; s.vx *= .6; s.vz *= .6; }
      if (s.beat && px * s.vx + pz * s.vz <= 0 && a > .02) s.beat(a); const over = (a < .0025 && Math.abs(s.vx) + Math.abs(s.vz) < .02) || o.gone; if (over) { this.swings.delete(o); if (!o.gone) o.matrix.toArray(s.p.mat, o.i * 16); continue; }
      // rotation about the pivot: the free end goes along (x, z); under the pivot for a hanging thing (y > 0), above it for a standing one
      const f = s.y > 0 ? -1 : 1; q1.setFromAxisAngle(v1.set(s.z * f, 0, -s.x * f).divideScalar(a || 1), a); const m = o.matrix.elements, py = o.pos.y + s.y; m4.makeRotationFromQuaternion(q1).multiply(o.matrix); v2.set(m[12] - o.pos.x, m[13] - py, m[14] - o.pos.z).applyQuaternion(q1); const t = m4.elements; t[12] = o.pos.x + v2.x; t[13] = py + v2.y; t[14] = o.pos.z + v2.z; m4.toArray(s.p.mat, o.i * 16); }
  }

  // ------------------------------------------------------------------ lights that move: one entry of W.lamps each, redrawn every .35 m
  /** lights.js sizes the halos for the lamps present at the start; gives them the same 32 spare places as the lamp map */
  lamps() { const L = this.G.render?.lights, W = this.W; if (!L?.halo || !L.hc) return; const n = L.max ?? W.lamps.length + 32; if (L.hc.count >= W.lamps.length + 32) return; const g = L.halo.geometry, grow = a => { const b = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); b.array.set(a.array); return b; }; this.halo = grow(g.attributes.aP); L.hc = grow(L.hc); const h = new THREE.InstancedBufferGeometry(); h.index = g.index; h.setAttribute('position', g.attributes.position); h.setAttribute('aP', this.halo); h.setAttribute('aC', L.hc); h.instanceCount = W.lamps.length; L.halo.geometry = h; }
  light(pos, o = {}) {
    const W = this.W; let l = this.lights.find(l => l.free); if (!l) { if (this.lights.length > 24) return null; l = { pos: V(), obj: { name: 'play_light' }, kind: 'play', lvl: 0 }; this.lights.push(l); W.lamps.push(l); const g = this.G.render?.lights?.halo?.geometry; if (g) g.instanceCount = W.lamps.length; }
    Object.assign(l, { free: false, on: true, color: 'warm', radius: 6, power: .3, fire: false, ...o }); l.last = null; this.moveLight(l, pos); return l;
  }
  moveLight(l, p) { l.pos.copy(p); if (l.last && l.last.distanceToSquared(p) < .12) return; (l.last ??= V()).copy(p); l.room = this.W.roomAt(p); this.W.lampsDirty = true; const h = this.halo ?? this.G.render?.lights?.halo?.geometry?.attributes?.aP, i = this.W.lamps.indexOf(l); if (h && i < h.count) { h.array.set([p.x, p.y, p.z, l.room ? -1 : 1], i * 4); h.needsUpdate = true; } }
  dark(l) { if (!l) return; l.on = false; l.free = true; this.W.lampsDirty = true; }

  // ------------------------------------------------------------------ gestures
  sockets() { const b = this.P.actor.bones; this.R = b.weapon_R ?? null; const l = b.hand_L; if (l) { this.L = new THREE.Object3D(); this.L.name = 'socket_L'; this.L.position.set(0, .075, .026); this.L.quaternion.set(0, Math.SQRT1_2, Math.SQRT1_2, 0); l.add(this.L); } }
  meta(clip) { return this.P.anim.meta[clip] ?? {}; }
  /** seconds of a named event of a clip */
  when(clip, ev, or = 0) { return this.meta(clip).events?.find(e => e.name === ev)?.t ?? or; }
  /**
   * Plays a gesture. on: { event: fn } each called once, also when the clip is missing; those not reached when it is cut short are dropped unless `sure`.
   * touch: { pos: Vector3 (world), side: 'R'|'L'|'RL', ev } the hand is brought exactly onto the point around that event.
   */
  perform(clip, { on = {}, end = null, touch = null, sure = false, until = .45, ...o } = {}) {
    const P = this.P, todo = { ...on }, fire = n => { const f = todo[n]; if (f) { delete todo[n]; f(); } }, has = P.anim.has(clip); this.perf = null;
    const h = P.playAction(has ? clip : 'interact', { state: 'ground', move: 0, fade: .16, until: has ? until : .4, onEvent: n => { if (has) fire(n); else for (const k in todo) fire(k); }, onEnd: c => { if (!c || sure) for (const k in todo) fire(k); end?.(!!c); }, ...o }); if (!h) { if (sure) for (const k in todo) fire(k); end?.(true); return null; }
    if (touch) this.ik = { h, side: touch.side ?? this.meta(clip).hand ?? 'R', pos: touch.pos.clone(), t: this.when(clip, touch.ev ?? 'touch', h.dur * .4), out: touch.out ?? .35, max: touch.max ?? .42 }; return h;
  }
  /** where to stand so that the hand of `clip` arrives at pos, coming from the side where the hero is (or with a given yaw) */
  spot(pos, clip, yaw = yawTo(this.P.pos, pos)) { const a = this.meta(clip).at ?? [0, .55, .8]; const s = at(pos, yaw, -a[0], -a[1]); s.y = this.P.pos.y; return { pos: s, yaw }; }
  /** walks there, then does it. pos: what is touched */
  reach(pos, clip, o = {}) { const s = this.spot(pos, clip, o.yaw), { yaw, near, ...rest } = o; this.X.approach(this.P, s.pos, s.yaw, () => this.perform(clip, { touch: { pos }, ...rest }), near ?? .14); }
  /** the arm is bent a little more or less than in the clip so that the palm really meets its target */
  bend(side, target, w) {
    const P = this.P, b = P.actor.bones, up = b['upperarm_' + side], fo = b['forearm_' + side], ha = b['hand_' + side], s = side === 'L' ? this.L : this.R; if (!up || !fo || !ha || !s || !P.pose?.spin) return;
    const H = v1.setFromMatrixPosition(up.matrixWorld), K = v2.setFromMatrixPosition(fo.matrixWorld), A = v3.setFromMatrixPosition(ha.matrixWorld), T = v4.copy(target).sub(V().setFromMatrixPosition(s.matrixWorld)).multiplyScalar(w).add(A), l1 = H.distanceTo(K), l2 = K.distanceTo(A), d = clamp(H.distanceTo(T), .16, l1 + l2 - .004), a = T.clone().sub(H).normalize(), n = K.clone().sub(H); n.addScaledVector(a, -n.dot(a)); if (n.lengthSq() < 1e-6) n.set(0, -1, 0); n.normalize();
    const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), K2 = H.clone().addScaledVector(a, x).addScaledVector(n, h), B = H.clone().addScaledVector(a, d), keep = ha.getWorldQuaternion(Q());
    P.pose.spin(up, q2.setFromUnitVectors(K.clone().sub(H).normalize(), K2.clone().sub(H).normalize())); K.setFromMatrixPosition(fo.matrixWorld); A.setFromMatrixPosition(ha.matrixWorld); P.pose.spin(fo, q2.setFromUnitVectors(A.clone().sub(K).normalize(), B.sub(K).normalize())); ha.getWorldQuaternion(q3); P.pose.spin(ha, keep.multiply(q3.invert()));
  }
  late() {
    if (this.frameId === this.G.now) return; this.frameId = this.G.now; const k = this.ik; if (k) { if (k.h.done) this.ik = null; else { const w = sm(k.t - .3, k.t - .02, k.h.t) * (1 - sm(k.t + .06, k.t + k.out, k.h.t)); if (w > .01) for (const s of k.side) { const p = V().setFromMatrixPosition((s === 'L' ? this.L : this.R).matrixWorld), d = p.distanceTo(k.pos); if (k.side === 'RL') continue; this.bend(s, k.pos, w * Math.min(1, k.max / Math.max(d, .01))); this.miss = d; } } }
    const b = this.nude && this.P.actor.bones.saya; if (b) { b.scale.setScalar(.001); b.updateMatrixWorld(true); } this.hands.late(); if (this.activity) this.safe('world', m => m.late?.());
  }

  // ------------------------------------------------------------------ activities: one at a time, they read the keys themselves
  /** a: { id, update(dt, I), stop(why), keys: true when the movement keys belong to it, tone, look: point (or fn) to watch, 'keep' = the lens stays as it is, view: options of look(), tool: E puts it down too, put(): may R leave it now? } */
  begin(a) { this.leave('next'); this.activity = a; a.t = 0; if (a.look !== 'keep') { if (a.look) this.look(a.look, a.view); else this.view(); } this.X.show(null); this.tell(a.id, 'start', a.tone); return a; }
  leave(why = 'end') { const a = this.activity; if (!a) return; this.activity = null; this.X.show(null); try { a.stop?.(why); } catch (e) { console.error('[play stop]', e); } this.unlook(why); this.tell(a.id, 'done', a.tone); }
  alarm(why) { if (this.activity) this.leave(why); this.lens = null; this.ik = null; this.hands.alarm(why); }
  loop(clip, o = {}) { const P = this.P; if (P.action?.name === clip) return P.action; return P.playAction(P.anim.has(clip) ? clip : 'idle', { state: 'ground', move: 0, loop: true, until: Infinity, fade: .2, ...o }); }
  /** the hero stands, sits or rides somewhere his feet do not carry him: place(dt) writes P.pos and returns the yaw */
  ride(clip, place, o = {}) { const P = this.P; P.stow?.(); P.startScript(1e9, () => { const y = place(this.G.dt); if (P.script) P.script.y0 = P.script.y1 = y; }, null, { yaw: P.yaw, clip: null, state: 'rest', ...o }); if (clip) P.anim.play(clip, { fade: .3, restart: true }); return P.script; }
  pose(clip, o) { this.P.anim.play(clip, { fade: .25, ...o }); }
  prompt(text, more = '', o = {}) { this.X.show({ text, more, pos: null, ...o }); }
  take(...actions) { const I = this.G.input; for (const a of actions) { I.pressed.delete(a); I.released.delete(a); } }

  // ------------------------------------------------------------------ frame
  /** true when the keys are taken: the rest of ui/interact.js has nothing to do */
  update(dt) {
    const t0 = performance.now(), { P } = this, I = this.G.input; this.time += dt; for (let i = this.timers.length - 1; i >= 0; i--) if (this.timers[i].t <= this.time) { const f = this.timers.splice(i, 1)[0].fn; try { f(); } catch (e) { console.error('[play timer]', e); } }
    this.stepSwings(dt); this.bodies.update(dt); if ((this.slowT -= dt) <= 0) { this.slowT = .25; this.slow(); } for (const k in this.mods) if (this.mods[k].update) this.safe(k, m => m.update(dt)); this.hands.update(dt, I); this.stepLens(dt, I); this.quiet(); this.storeys(dt);
    const a = this.activity; let own = false; if (a) { a.t += dt; const steer = Math.hypot(I.move.x, I.move.y) > .3; if (P.dead || P.lockTarget) this.leave('alarm'); else if (I.hit('jump') || I.hit('dodge') || (steer && !a.keys && a.t > .3)) { const why = I.hit('dodge') ? 'dodge' : I.hit('jump') ? 'jump' : 'move'; this.leave(why); if (why !== 'move') this.take('jump', 'dodge'); } else if (I.hit('draw') || (a.tool && a.t > .3 && I.hit('interact'))) { this.take('draw', 'interact'); if (a.t > .3 && (a.put?.() ?? true)) this.leave('put'); own = this.activity === a; }   // the tool goes down, the sword stays where it is
      else { a.update?.(dt, I); own = this.activity === a; this.take('attack', 'heavy', 'draw', 'interact'); }   // also when that key has just ended it: one press, one effect
      }
    this.last = performance.now() - t0; this.ms = damp(this.ms, this.last, 1, dt); return own;
  }
  /** the hints of the first minutes (ui/hud.js, HINTS) wait while he is busy with something: their clock stands still, they come back on open ground */
  quiet() {
    const hud = this.G.ui?.hud; if (!hud?.hints || this.hud === hud) return; this.hud = hud; const hints = hud.hints.bind(hud);
    hud.hints = (dt, P, busy) => { const on = !!(this.activity || this.hand || this.X.walk || this.X.shown || P.seat || P.inWater || P.script || P.action), t = hud.hintT; hints(dt, P, busy || on); if (on && hud.hintT > t && !hud.hint.classList.contains('done')) hud.hintT = t; };
  }
  /** the lamp map is one picture seen from above: the lamps of the other storeys would pull the light of a tower away from the floor he stands on. They go down while he is on this one */
  storeys(dt) {
    const R = this.P.room; if (R !== this.storey) { this.storey = R; this.hush ??= new Map(); for (const l of this.W.lamps) if (l.room && l.room !== R && R && l.room.obj === R.obj && Math.abs(l.room.center.y - R.center.y) > 1.5) { if (!this.hush.has(l)) this.hush.set(l, { full: l.power, k: 1 }); } }
    for (const [l, h] of this.hush ?? []) { const off = R && l.room !== R && l.room.obj === R.obj, to = off ? 0 : 1; if (h.set !== undefined && l.power !== h.set) h.full = l.power; if (h.k !== to) { h.k = to ? Math.min(1, h.k + dt * 2.5) : Math.max(0, h.k - dt * 2.5); this.W.lampsDirty = true; } l.power = h.set = h.full * h.k; if (h.k === 1 && to) this.hush.delete(l); }
  }
  slow() { const P = this.P.pos; for (const o of this.far ?? []) if (!o.userData.off) o.visible = Math.abs(o.position.x - P.x) < 80 && Math.abs(o.position.z - P.z) < 80; for (let i = this.reverts.length - 1; i >= 0; i--) { const r = this.reverts[i]; if (!r.due) continue; const d = flat(P, r.pos); if (d > 40 || (d > 10 && !this.seen(r.pos, 2))) { this.reverts.splice(i, 1); try { r.fn(); } catch (e) { console.error('[play dawn]', e); } } } for (const k in this.mods) if (this.mods[k].slow) this.safe(k, m => m.slow(P)); this.hands.slow(P); }
}
export { U, V, Q, clamp, wrap, flat, yawTo, Grid };
