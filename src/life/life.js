// The living valley (G.life): the people of people.js, the animals of beasts.js and the ambient life of ambient.js.
//  life.npcs [{ pos, yaw, eye, label, inside, state }]   life.cats, life.animals [{ kind, pos, state, target, feed, call, follow }]   life.children   life.interactables [{ pos, label, verb, reach, enabled, run(player) }]
//  life.stats { ms, active, stuck, ghosts }   life.snapAll() puts everybody where the clock wants him
import * as THREE from 'three';
import { loadModel } from '../core/world.js';
import { actorMaterial } from '../render/materials.js';
import { CAST, ROUTES } from './people.js';
import { PETS } from './households.js';
import { Roads } from './roads.js';
import { Places } from './places.js';
import { Person } from './person.js';
import { PAIRS } from './voices.js';
import { herds, pets, Ox } from './beasts.js';
import { loadClips, loadKit, build } from './people-kit.js';
import { bokken, hole, shovel, ladder } from './things.js';
import { tool, fit } from './hand.js';
import { V, flat, yawTo, wrap, rand, clamp } from './walk.js';
const MAX = 30, NEAR = 48, SHOW = 78, F = new THREE.Frustum(), M = new THREE.Matrix4(), sph = new THREE.Sphere(), va = V(), lens = new THREE.PerspectiveCamera();

class Village {
  constructor(G) { Object.assign(this, { G, npcs: [], cats: [], animals: [], children: [], interactables: [], active: [], wild: [], closing: [], missing: [], stats: { ms: 0, active: 0, stuck: 0, ghosts: 0, stairs: 0, rejected: [] }, eye: V(), night: 0, snow: 0, storm: false, drawn: false, fight: { t: -99, pos: V() }, bedShift: 0, steps: 0, last: null, sortT: 0, metT: 0, lampT: 0, said: {}, propLib: new Map(), ambient: null }); }
  async init() {
    const G = this.G, W = G.world, [, S, P] = await Promise.all([loadKit(), loadClips(), loadModel('play_props')]); this.meta = S.meta; this.propSrc = P?.scene ?? null; this.places = new Places(this); this.roads = new Roads(W, (x, z) => this.places.floor(x, z)); this.sense(); this.tours = new Map(); this.darts = [];
    for (const [i, d] of CAST.entries()) try { this.npcs.push(new Person(this, d, i)); } catch (e) { console.warn('[life]', d.id, e); }
    this.children = this.npcs.filter(n => n.kid); this.snapAll(); const own = pets(this, PETS); this.cats = own.filter(p => !p.dog); this.pets = own; this.wild = herds(this); this.snowmen = [['square', 'lake_shore'], ['hamlet_sq', 'hamlet_sq']].map(([id, at]) => { const path = q => this.G.world.sample(q.pos.x, q.pos.z, 1), q = this.places.open(at).filter(q => !q.ring && !this.places.held.has(this.places.key(q))).sort((p, q) => path(p) - path(q))[0]; if (!q) return null; for (const o of [q, q.pair]) if (o) this.places.held.set(this.places.key(o), this); return { id, pos: q.pos, ry: q.ry, step: 0 }; }).filter(Boolean); const y = this.npcs.find(n => n.d.ox); if (y) this.ox = new Ox(this, y); this.animals = [...own.filter(p => p.dog), ...this.wild]; this.interactables = [...this.npcs, ...own].map(o => o.target);
    this.yard(); try { this.ambient = await (await import('./ambient.js')).create(G); } catch (e) { console.warn('[life] no ambient life', e); }
    const E = G.events, clash = d => { this.fight.t = G.now; this.fight.pos.copy(d?.pos ?? G.player.pos); }; E.on('hit', clash); E.on('swing', d => { if (G.combat?.active) clash(d); for (const c of this.cats) if (c.far < 9) c.flee(G.player.pos); }); E.on('lamp', ({ lamp, on }) => { if (on || !lamp.fire || this.relit) return; const n = this.active.find(n => !n.inside && !n.kid && n.mode === 'at' && !n.mood && flat(n.pos, lamp.pos) < 4.5); if (!n) return; this.relit = { lamp, t: 7 }; n.say('Qui a soufflé le feu ? Laissez, je le rallume.'); }); E.on('bell', d => { if (d?.pos) for (const c of this.cats) if (flat(c.pos, d.pos) < 14) c.flee(d.pos); }); return this;
  }
  /** the ladders against the porch roof of the hamlet, the straw target of the archer in the castle yard */
  yard() {
    const G = this.G; for (const s of this.places.ledge ?? []) { const h = s.lip.y - s.near.y, o = ladder(h + .5, .75); o.position.set(s.pos.x, s.near.y, s.lip.z - .75); G.scene.add(o); o.updateMatrixWorld(true); }
    const x = -316.4, z = 121, y = this.places.floor(x, z), t = y !== null && this.prop('target_a', G.scene, false); if (!t) return; t.position.set(x, y, z); t.rotation.set(0, Math.PI / 2, 0); t.traverse(o => { o.castShadow = o.receiveShadow = true; }); t.updateMatrixWorld(true); this.butt = V(x + .08, y + 1.12, z);
  }
  /** an arrow leaves the bow and stays in the straw; six at the most */
  shoot(n) { const B = this.butt, b = n.actor?.bones.hand_L; if (!B || !b || n.far > 60) return; const o = this.prop('arrow_a', this.G.scene, false); if (!o) return; const p = V().setFromMatrixPosition(b.matrixWorld), q = B.clone().add(V(.12, rand(-.3, .3), rand(-.3, .3))); this.darts.push({ o, p, q, t: 0, d: Math.max(.2, p.distanceTo(q) / 38) }); const d = q.clone().sub(p).normalize(); o.quaternion.setFromUnitVectors(V(0, 1, 0), d); if (this.darts.length > 6) this.darts.shift().o.removeFromParent(); this.fly(0); }
  fly(dt) { for (const a of this.darts) if (a.t < 1) { a.t = Math.min(1, a.t + dt / a.d); a.o.position.lerpVectors(a.p, a.q, a.t); a.o.position.y += Math.sin(a.t * Math.PI) * .12; a.o.updateMatrixWorld(true); } }
  /** a long walk by its name, and a point of it */
  tour(id) { let t = this.tours.get(id); if (t === undefined) { const n = ROUTES[id] ?? this.W.layout.routes?.find(r => r.id === id)?.path; this.tours.set(id, t = n ? this.roads.tour(n) : null); } return t; }
  along(R, d) { const P = R.P; let i = 1; while (i < P.length - 1 && P[i].d < d) i++; const a = P[i - 1], b = P[i], k = clamp((d - a.d) / (b.d - a.d || 1), 0, 1); return { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, z: a.z + (b.z - a.z) * k }; }
  sense() { const G = this.G, P = G.player; this.night = G.sky?.night ?? 0; this.snow = G.weather?.snow ?? 0; this.storm = G.weather?.name === 'blizzard'; this.drawn = !!P?.armed && !P.dead; if (G.freeCam) this.eye.set(...G.freeCam.pos); else this.eye.copy(P?.pos ?? G.camera.position); }
  get hours() { return this.G.sky?.hours ?? 12; }
  hour(a, b) { const h = this.hours; return a < b ? h >= a && h < b : h >= a || h < b; }
  quota() { if (this.steps <= 0) return 0; const n = Math.min(3, this.steps); this.steps -= n; return n; }
  snapAll() { for (const n of this.npcs) { n.mood = null; n.talkT = 0; n.slide = null; n.shut(); n.row = null; } for (const n of this.npcs) n.clock(this.hours, true); }

  // ------------------------------------------------------------------ ways
  houseAt(p) { const r = this.W.roomAt(va.set(p.x, p.y + .8, p.z)); return r ? this.places.house(r.obj) : null; }
  get W() { return this.G.world; }
  /** out of one house, along the paths, into another */
  route(from, H1, s, who) {
    const H2 = s.house, near = s.near ?? s.pos, out = [], pt = (p, o) => ({ x: p.x, y: p.y, z: p.z, ...o }); if (H1 === H2 && (H1 || flat(from, near) < 14)) return [pt(near, { lazy: true, room: !!H2 })]; let a = from; if (H1?.entry) { const e = H1.entry; out.push(pt(e.inn, { lazy: true, room: true }), pt(e.out, { gate: e })); a = e.out; }
    const b = H2?.entry ? H2.entry.out : near; if (flat(a, b) > 14) { const way = this.roads.way(a, b); if (way) { const l = way.slice(); while (l.length > 1 && flat(a, l[1]) < flat(l[0], l[1])) l.shift(); while (l.length > 1 && flat(b, l.at(-2)) < flat(l.at(-1), l.at(-2))) l.pop(); const k = .35 + (who.i % 4) * .18; l.forEach((n, i) => { const p = l[Math.max(0, i - 1)], q = l[Math.min(l.length - 1, i + 1)], d = flat(p, q) || 1, o = { lazy: i === 0 || n.open }; o.w = n.w; if (!o.lazy) { o.sx = n.x - (q.z - p.z) / d * k; o.sz = n.z + (q.x - p.x) / d * k; } out.push(pt(n, o)); }); } }
    out.push(pt(b, { lazy: true })); if (H2?.entry) out.push(pt(H2.entry.inn, { gate: H2.entry, room: true }), pt(near, { lazy: true, room: true })); return out;
  }
  inDoor(d, who) { const c = d.center, P = this.G.player; return this.active.some(n => n !== who && flat(n.pos, c) < 1.1) || (P && flat(P.pos, c) < 1.2); }

  // ------------------------------------------------------------------ what one sees
  inView(p, r = 1.5) { sph.center.set(p.x, p.y + .9, p.z); sph.radius = r; return F.intersectsSphere(sph); }
  watched(n) { return n.far < 40 && this.inView(n.pos); }
  awakeBeast(b) { b.far = b.pos.distanceTo(this.eye); return !b.hours || b.hours[1] - b.hours[0] >= 24 || this.hour(...b.hours); }
  scareHerd(b, from) { for (const o of this.wild) if (o.herd === b.herd && flat(o.pos, b.pos) < (b.kind === 'hen' ? 2.5 : 18)) o.startle(from); }
  playing(p, r) { let b = null; for (const c of this.children) if (c.detail && !c.inside && c.tour?.kind === 'play' && !c.mood && flat(c.pos, p) < r) { r = flat(c.pos, p); b = c; } return b; }
  fightNear(p, r) { return this.G.now - this.fight.t < 5 && flat(this.fight.pos, p) < r; }
  light(l, on) { if (l.on !== on) this.W.setLamp(l, on); }
  /** the hole an ice fisherman has cut, in front of him */
  holeAt(s) { const x = s.pos.x + Math.sin(s.ry) * 1.8, z = s.pos.z + Math.cos(s.ry) * 1.8; const y = (this.places.floor(x, z) ?? s.pos.y) + .01; if (!this.ice) this.ice = hole(this.G, x, y, z); else { this.ice.position.set(x, y, z); this.ice.updateMatrixWorld(true); } }
  prop(name, bone, left) { let g = this.propLib.get(name); if (g === undefined && (name === 'bokken' || name === 'shovel')) this.propLib.set(name, g = name === 'shovel' ? shovel() : bokken()); if (g === undefined && (g = tool(name) ?? undefined)) this.propLib.set(name, g); if (g === undefined) { g = this.propSrc?.getObjectByName(name) ?? null; g?.traverse(o => { if (o.isMesh) o.material = actorMaterial(o.material); }); this.propLib.set(name, g); } if (!g || !bone) return null; const o = left ? fit(g.clone(), name) : g.clone(); o.position.set(0, 0, 0); if (left) { o.position.set(0, .075, .026); o.quaternion.set(0, Math.SQRT1_2, Math.SQRT1_2, 0); } bone.add(o); return o; }
  /** a shared line, not more often than every `gap` seconds */
  word(n, key, gap = 10) { if (this.G.now - (this.said[key] ?? -99) < gap) return; this.said[key] = this.G.now; n.say(key !== 'react' ? n.voice.any(key) : n.inside ? n.voice.draw('react') : n.voice.any(n.kid ? 'child_react' : 'adult_react')); }

  // ------------------------------------------------------------------ frame
  update(dt) {
    const t0 = performance.now(), G = this.G, W = G.world, P = G.player, h = this.hours; this.sense(); this.steps = 8; this.fly(dt); build(.6); const cam = G.freeCam ? lens.copy(G.camera, false) : G.camera; if (G.freeCam) { cam.position.set(...G.freeCam.pos); cam.lookAt(...G.freeCam.look); } cam.updateMatrixWorld(); F.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const leap = this.last === null ? 1 : Math.abs(wrap((h - this.last) / 24 * 6.2832)) * 3.82, fast = leap > .02 + dt * 40 / (G.sky?.dayLength ?? 1440) * 24; if (fast) this.jump = true; else if (this.jump) { this.jump = false; this.snapAll(); } this.last = h;   // the clock was set, or somebody slept: once it has settled everybody is where he should be
    if ((this.sortT -= dt) < 0) { this.sortT = .3; this.pick(); }
    this.turn = ((this.turn ?? 0) + 1) % 24; for (let i = 0; i < this.npcs.length; i++) { const n = this.npcs[i]; n.acc += dt; if (i % 24 === this.turn) n.clock(h); if (!n.detail) { if (i % 24 === this.turn) { n.glide(n.acc); n.acc = 0; } continue; } this.one(n); }
    for (const p of this.pets) { p.far = p.pos.distanceTo(this.eye); p.update(dt); } for (const b of this.wild) b.update(dt); this.ox?.update(dt);
    for (let i = this.closing.length - 1; i >= 0; i--) { const c = this.closing[i]; if ((c[1] -= dt) > 0 || this.inDoor(c[0])) continue; if (c[0].target) { c[0].toggle(0); G.events.emit('door', { door: c[0], open: false }); } this.closing.splice(i, 1); }
    if (this.relit && (this.relit.t -= dt) < 0) { if (!this.relit.lamp.on) W.setLamp(this.relit.lamp, true); this.relit = null; }
    if (P?.push) this.apart(P, dt); if (P && (this.metT -= dt) < 0) { this.metT = .3; this.feelings(P); this.meet(); } if ((this.lampT -= dt) < 0) { this.lampT = 2; this.lamps(); this.snowman(); } this.lanterns(); if ((this.fog = (this.fog ?? 1) - dt) < 0) { this.fog = 1.6 + Math.random(); for (const n of this.active) if (n.far < 11 && !n.inside && n.on && n.actor.bones.head) { va.setFromMatrixPosition(n.actor.bones.head.matrixWorld); const f = V(Math.sin(n.yaw), 0, Math.cos(n.yaw)); this.ambient?.puff?.(va.clone().addScaledVector(f, .2), f, .35); } }
    const ms = performance.now() - t0; this.stats.ms += (ms - this.stats.ms) * .05; this.stats.active = this.active.length; this.ambient?.update?.(dt);
  }
  /** who is simulated in full: outside and close, or in a house one can look into */
  pick() {
    const room = this.G.player?.room?.obj, l = []; for (const n of this.npcs) { n.far = n.pos.distanceTo(this.eye); const H = n.inside ? n.spot?.house ?? null : null; n.vis = n.far < SHOW && (!H || H.obj === room || (n.far < 26 && H.shown)); if (n.vis) l.push(n); } l.sort((a, b) => a.far - b.far); l.length = Math.min(l.length, MAX); const set = new Set(l);
    for (const n of this.npcs) { const d = set.has(n) && n.far < NEAR; if (set.has(n)) n.attach(); if (d && !n.detail) n.wake(); else if (!d && n.detail) n.sleep(); if (!set.has(n)) { n.show(false); n.seen = false; } } this.active = l.filter(n => n.detail); this.mid = l.filter(n => !n.detail); for (const n of this.mid) { if (!n.detail) n.wake(); if (n.w.path === null && n.mode === 'go' && n.route[0]) n.route[0].lazy = false; } this.active = l;
  }
  one(n) {
    const dt = Math.min(n.acc, .2), view = this.inView(n.pos), gap = n.far < 18 ? 0 : n.far < 40 ? .03 : .09; if (n.acc < (view ? gap : .06)) return; n.acc = 0; n.far = n.pos.distanceTo(this.eye); (n.good ??= V()).copy(n.pos); n.step(dt); if (!Number.isFinite(n.pos.x + n.pos.y + n.pos.z + n.w.yaw + n.w.speed)) { if (!(this.stats.nan)) console.warn('[life] lost', n.id, n.mode, n.mood?.kind, n.w.yaw, n.w.speed, n.w.want, JSON.stringify(n.route[0] ?? null), !!n.slide); this.stats.nan = (this.stats.nan ?? 0) + 1; n.pos.copy(n.good); n.w.yaw = n.w.want = 0; n.w.speed = 0; n.w.stop(); n.route = []; n.settle(true); } if (!n.actor) return; n.show(true); n.seen = view && n.far < 40; n.actor.root.visible = view; if (!view) return; const l = n.far < 9 ? 0 : n.far < 28 ? 1 : 2; if (n.actor.want !== l) { n.actor.setLod(l); n.actor.shade(n.far < 30 && !n.inside); } n.draw(dt);
  }
  /** how the people around take the hero */
  feelings(P) {
    const guards = this.npcs.filter(n => n.guard && !n.asleep); for (const n of this.active) {
      if (n.asleep || n.slide || Math.abs(P.pos.y - n.pos.y) > 3) continue; const d = flat(P.pos, n.pos), same = n.inside === !!P.room; n.target.enabled = d < 5 && n.on && n.mode !== 'rise'; if (n.mood) continue; if (!n.guard && this.fightNear(n.pos, 22) && !n.inside) { n.runFrom(this.fight.pos, 12); continue; }
      if (this.drawn && same && !this.G.combat?.active) { if (n.guard) { if (d < 15) n.feelNow('warn'); } else if (n.kid && d < 8) { const g = this.active.find(a => !a.kid && a.inside === n.inside && flat(a.pos, n.pos) < 6); g ? n.feelNow('hide', { behind: g }) : n.runFrom(P.pos, 8); } else if (d < 7.5 && n.feelNow('scared')) { this.word(n, 'react', 9); this.alarm ??= this.G.now; } }
      else if (!this.drawn && same && d < 3.4 && n.talkT <= 0 && (P.speed ?? 0) < 3 && (n.bowT -= .3) < 0 && Math.abs(wrap(yawTo(n.pos, P.pos) - n.yaw)) < 1.3 && !n.busy && (n.mode === 'at' || n.w.path)) { n.bowT = rand(60, 140); n.feelNow('bow', { at: P }); if (n.inside) this.word(n, this.night > .6 ? 'night_intruder' : 'adult_greet', 14); }
    }
    this.intruder(P); if (!this.drawn) this.alarm = null; else if (this.alarm && this.G.now - this.alarm > 3) { this.alarm = this.G.now + 30; const g = guards.filter(n => !n.mood && !n.inside && flat(n.pos, P.pos) < 140).sort((a, b) => flat(a.pos, P.pos) - flat(b.pos, P.pos))[0], c = this.active.find(n => n.mood?.kind === 'scared' && !n.kid); if (g && c) { this.word(c, 'guard_call', 20); g.fetch(P.pos); this.sent = g.id; } }
  }
  /** at night, in a house where people sleep: one wakes and asks, and after a moment the hero is shown out */
  intruder(P) {
    const o = P.room?.obj, H = o && this.hour(21.8, 5.2) && !P.seat && this.G.state === 'play' && !this.G.ui?.dipping ? this.places.house(o) : null, home = H?.entry && this.npcs.filter(n => n.spot?.house === H && n.mode === 'at' && !n.kid); if (!home?.length || !home.some(n => n.asleep) || home.some(n => /minka_a_2|castle|pagoda|onsen/.test(n.d.home))) { this.break = 0; return; }
    const t = this.break = (this.break ?? 0) + .3, n = home.slice().sort((a, b) => flat(a.pos, P.pos) - flat(b.pos, P.pos))[0]; if (t > 2.4 && t <= 2.71) n.say(n.voice.any('night_intruder')); if (t < 13) return; this.break = -4; n.say(n.voice.any('night_out')); const E = H.entry, out = () => { P.teleport(E.out.x, E.out.y + .05, E.out.z, E.yaw); if (E.door?.target) { E.door.toggle(0); this.G.events.emit('door', { door: E.door, open: false }); } }; this.G.ui?.dip ? this.G.ui.dip(out) : out();
  }
  /** nobody stands inside the hero: he is pushed out, softly */
  apart(P, dt) { if (P.seat || P.dead) return; for (const n of this.active) { if (n.far > 6 && !this.G.freeCam || !n.on || Math.abs(n.pos.y - P.pos.y) > 1.2) continue; const dx = P.pos.x - n.pos.x, dz = P.pos.z - n.pos.z, d = Math.hypot(dx, dz), r = n.kid ? .36 : .44; if (d < r && d > .001) { const k = (1 - d / r) * 26 * dt / d; P.push.x += dx * k; P.push.z += dz * k; } } }
  /** people who cross bow to each other; two who talk are now and then overheard */
  meet() {
    const l = this.active.filter(n => !n.inside && !n.kid && !n.mood && n.talkT <= 0 && n.on && n.far < 30); for (const a of l) { a.friend = null; if (a.mode === 'at' && a.spot?.pair) a.friend = l.find(b => b.spot === a.spot.pair && b.mode === 'at') ?? null; } for (const a of l) if (a.mode === 'go' && a.w.path && this.G.now > (a.metAt ?? 0)) { const b = l.find(b => b !== a && flat(a.pos, b.pos) < 2.4 && flat(a.pos, b.pos) > .8 && this.G.now > (b.metAt ?? 0) && Math.abs(wrap(yawTo(a.pos, b.pos) - a.yaw)) < .8); if (!b) continue; a.metAt = b.metAt = this.G.now + rand(25, 60); a.feelNow('bow', { at: b }); if (!b.busy && !b.low) b.feelNow('bow', { at: a }); }
    const P = this.G.player; if (this.G.now < (this.hearT ?? 20) || (P.speed ?? 0) > 1 || this.drawn) return; const a = l.find(n => n.friend && n.far < 6); if (!a) return; this.hearT = this.G.now + rand(80, 140); const q = PAIRS[Math.random() * PAIRS.length | 0]; a.say(q[0], 2.6); this.closingWord = setTimeout(() => { if (a.friend && this.G.state === 'play') a.friend.say(q[1], 3); }, 2700);
  }
  /** the children roll a ball in the morning, put another on it, and leave a snowman that lasts until the night */
  snowman() {
    const h = this.hours; for (const s of this.snowmen) { const step = h < 9.2 || h > 23 ? 0 : h < 9.8 ? 1 : h < 10.5 ? 2 : 3; s.open = step > 0 && step < 3; if (step === s.step) continue; s.step = step; s.o?.removeFromParent(); s.o = null; if (!step) continue; const n = step === 3 ? 'snowman_a' : 'snowball_big_a', g = this.prop(n, this.G.scene, false); if (!g) continue; g.traverse(o => { o.castShadow = o.receiveShadow = true; }); g.position.copy(s.pos); g.rotation.set(0, s.ry, 0); g.scale.setScalar(step === 1 ? .55 : 1); g.updateMatrixWorld(true); s.o = g; }
  }
  /** the two closest lanterns that walk about give light */
  lanterns() {
    const play = this.G.interact?.play; if (!play?.light) return; this.glow ??= [null, null]; const l = this.night > .35 ? this.active.filter(n => n.on && n.actor.tool === 'lantern' && n.far < 45).slice(0, 2) : []; for (let i = 0; i < 2; i++) { const n = l[i]; if (!n) { if (this.glow[i]) { play.dark(this.glow[i]); this.glow[i] = null; } continue; } va.setFromMatrixPosition(n.actor.bones.weapon_R.matrixWorld); va.y -= .25; if (!this.glow[i]) this.glow[i] = play.light(va, { color: 'warm', radius: 6, power: .55 }); else play.moveLight(this.glow[i], va); }
  }
  /** a house is lit from dusk until its people sleep; the street lamps are lit one after the other at dusk (Akari goes round) and go down late, one in three stays */
  lamps() {
    const dark = this.hour(16.6, 7.2), late = this.hour(23.3, 5), W = this.W, up = new Map(); for (const n of this.npcs) if (n.inside && n.spot?.house) { const o = n.spot.house.obj; up.set(o, (up.get(o) ?? false) || !n.asleep); } let dirty = false; const set = (l, v) => { if (l.want === v) return; l.want = v; if (l.on !== v) { l.on = v; dirty = true; } };
    W.lamps.forEach((l, i) => { if (l.fire || l.kind === 'play') return; if (l.room) { if (up.has(l.obj)) set(l, dark ? up.get(l.obj) : true); } else if (/lantern/.test(l.kind)) set(l, this.hour(16.5 + (flat(l.pos, { x: 0, z: 90 }) < 62 ? .5 + (i * 7 % 12) * .11 : 0), 7.4) && !(late && i % 3)); }); if (dirty) W.lampsDirty = true;
  }
}
export const create = G => new Village(G).init();
