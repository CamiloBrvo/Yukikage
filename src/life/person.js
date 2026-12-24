// One inhabitant: his day by the hour, his way there, what he does, and how he takes the hero, a drawn sword or a fight.
// Three depths: far (only the clock and a point that slides along its route), middle (body at a reduced rate), near (search, doors, avoidance, words).
import { Walker, V, wrap, flat, yawTo, rand, clamp, damp, choose, stand } from './walk.js';
import { makePerson } from './people-kit.js';
import { Voice } from './voices.js';
import { GUARDS, HEARTH, PLACES } from './people.js';
import { COMMON } from './households.js';
import { surfaceOf } from '../player/parkour.js';
import { quilt } from './things.js';
const t1 = V(), t2 = V(), LOW = /^(seiza|cross|kneel|floor|seat|lie|squat)$/;
/** what is held for a clip: tool of the people kit, or props (play_props) in the right and left hand */
const TOOL = { sweep: 'broom', chop: 'axe', fish_wait: 'rod', guard_stand: 'spear', guard_walk: 'spear', guard_salute: 'spear', carry_bucket: 'bucket', hammer_anvil: 'hammer', carry_umbrella: 'umbrella', carry_lantern: 'lantern', play_shamisen: 'shamisen', play_biwa: 'shamisen', baby_rock: 'baby', carry_tray: 'tray', serve: 'tray' };
const PROP = { eat_bowl: ['chopsticks_a', 'bowl_rice_a'], tea_sip: ['bowl_soup_a'], write_brush: ['brush_a'], glue_brush: ['brush_a'], read_scroll: [null, 'letter_a'], hammer: ['hammer_a'], play_top: ['toy_top_a'], throw_snow: ['snowball_a'], stick_fight: ['bokken'], carry_wood: ['wood_armful_a'] };
/** pause between two turns of a clip that does not loop, and what one does meanwhile */
const REST = { chop: ['chop_ready', .5, 1.6], pray: ['idle', 3, 9], well_pull: ['idle', 2, 6], pour: ['idle', 5, 12], take_low: ['idle', 1.5, 5], hang_up: ['idle', 2, 6], hammer: ['idle', .2, .8], throw_snow: ['idle', 1, 5], idle_look: ['idle', 3, 9], idle_stretch: ['idle', 5, 14], serve: ['sit', 4, 9], tea_pour: ['sit', 4, 9], open_drawer: ['idle', 2, 6], ring: ['idle', 8, 15], guard_salute: ['guard_stand', 9, 20] };

const r0 = n => n.row?.[4] === 'carry_lantern';
export class Person {
  constructor(L, d, i) {
    const G = L.G; Object.assign(this, { L, G, W: G.world, P: L.places, i, d, id: d.id, name: d.name, label: d.label, age: d.age, day: d.day, kid: d.age < 14, guard: GUARDS.has(d.id), hearth: HEARTH[d.id] ?? 0, voice: new Voice({ ...d, guard: GUARDS.has(d.id) }, PLACES[d.home], COMMON, i), mode: 'at', state: 'at', mood: null, route: [], spot: null, held: null, row: null, rowN: 0, inside: false, far: 999, acc: 0, offset: ((i * 37) % 17 / 16 - .5) * .22, t: rand(2), dead: false, fails: 0, talkT: 0, lookW: 0, lookY: 0, bowT: rand(30), actor: null, detail: false, seen: false, goT: 0 });
    this.eye = this.kid ? 1.05 : 1.5; this.w = new Walker(G, V(d.day[0] ? 0 : 0, 0, 40), rand(6), { r: .24, h: this.kid ? 1 : 1.45, turn: this.kid ? 9 : 6 }); this.w.quota = () => L.quota(); this.pos = this.w.pos; this.pace = d.pace ?? (this.kid ? 1.5 : d.age > 60 ? .95 : 1.2 + (i % 5) * .06);
    this.target = { pos: V(), label: d.label, verb: 'Parler', reach: 2.1, weight: -.1, enabled: false, run: P => this.talk(P) };
  }
  get yaw() { return this.w.yaw; }
  get moving() { return this.mode === 'go' || !!this.w.path; }
  get meta() { return this.L.meta; }

  // ------------------------------------------------------------------ the day
  rowAt(h) { h = (h - this.offset + 24) % 24; return this.day.find(r => h >= r[0] && h < r[1]) ?? this.day.at(-1); }
  /** nobody stays out in a blizzard, but for the guards */
  shelter(r) { if (!this.L.storm || this.guard) return r; if (/^(sit|bed|cook|work|play|pray)/.test(r[3]) && this.P.homes(r[2]).length && !/bath|fish|kiln/.test(r[3])) return r; return this.indoors ??= [0, 24, this.d.home, 'sit:tea', 'warm_sit']; }
  clock(h, snap = false) {
    const r = this.shelter(this.rowAt(h)); if (r === this.row) return; if (!snap && (this.mood || this.talkT > 0 || this.slide)) return; this.row = r; this.rowN++; this.begin(snap);
  }
  begin(snap) {
    const [, , id, use, clip] = this.row, tour = use === 'round' || use === 'walk' ? 'round' : use === 'haul' ? 'haul' : use === 'lights' ? 'lights' : /run_play/.test(clip) && !this.P.homes(id).length || (clip === 'run_play') ? 'play' : null; this.tour = tour ? { kind: tour, n: 0 } : null;
    const s = tour === 'lights' ? this.nextLamp() : this.P.spot(this, id, tour ? 'stand' : use, clip); this.go(s, snap);
  }
  /** the next place of a round, a haul or a game */
  onward() { const T = this.tour, id = this.row[2]; T.n++; this.rowN++; if (T.kind === 'lights') { const s = this.nextLamp(); if (s) return this.go(s); this.tour = null; } const m = T.kind === 'play' && T.n % 2 && this.L.snowmen?.find(m => m.id === id && m.open); if (m) { const a = this.i * 2.1, x = m.pos.x + Math.sin(a) * .95, z = m.pos.z + Math.cos(a) * .95, y = stand(this.W, x, z, m.pos.y, .2, 1, .5); if (y !== null) return this.go(this.P.take({ pos: V(x, y, z), near: V(x, y, z), ry: a + Math.PI, house: null, build: true }, this)); } const s = this.P.outside(this.P.area(id) ? id : 'square', this, ''); this.go(s); }
  /** a guard is called: he runs there */
  fetch(p) { if (this.mode === 'rise' || this.slide) return; this.keep(); this.w.stop(); this.route = this.L.route(this.pos, this.inside ? this.L.houseAt(this.pos) : null, { pos: p.clone(), near: p.clone(), house: null }, this); this.errand = true; this.low = false; this.mode = 'go'; }
  nextLamp() { const l = this.W.lamps.filter(l => !l.on && !l.room && !l.fire && /lantern/.test(l.kind) && flat(l.pos, { x: 0, z: 90 }) < 62).sort((a, b) => flat(a.pos, this.pos) - flat(b.pos, this.pos))[0]; if (!l) return this.P.outside('street_all', this, ''); for (let k = 0; k < 12; k++) { const a = k * .5236, x = l.pos.x + Math.sin(a) * .9, z = l.pos.z + Math.cos(a) * .9, f = this.P.floor(x, z), y = f === null ? null : stand(this.W, x, z, f); if (y !== null) return this.P.take({ pos: V(x, y, z), near: V(x, y, z), ry: yawTo({ x, z }, l.pos), house: null, lamp: l }, this); } return this.P.outside('street_all', this, ''); }

  // ------------------------------------------------------------------ the way
  go(s, snap = false) {
    if (!s) return; const from = this.spot; this.spot = s; this.goT = 0; this.fails = 0; if (from && from.pos === s.pos && !snap && this.mode === 'at') return this.settle(!this.seen); const H1 = this.inside ? from?.house ?? this.L.houseAt(this.pos) : null; this.w.stop(); this.run = null;
    if (snap) { this.route = []; return this.settle(true); } this.route = this.L.route(this.pos, H1, s, this); this.leave(from);
  }
  /** gets up first when somebody may be looking */
  leave(from) {
    const start = () => { this.mode = 'go'; this.low = false; this.wait = 0; }; if (!this.seen || !this.actor || !this.low) { if (this.low && from?.near) this.pos.copy(from.near); return start(); }
    const A = this.actor.anim, lie = this.meta[A.current]?.posture === 'lie', clip = lie ? 'get_up' : this.bench ? 'bench_up' : 'stand_up', sp = lie ? 1.7 : 1, d = A.duration(clip) / sp; this.dress(null); A.play(A.has(clip) ? clip : 'idle', { fade: .3, restart: true, loop: false, speed: sp }); this.mode = 'rise'; this.slide = { p: this.pos.clone(), q: (from?.near ?? this.pos).clone(), t: 0, d, from: .55, end: start };
  }
  settle(snap = false) {
    const s = this.spot, r = this.row; this.mode = 'at'; this.route = []; this.run = null; this.w.stop(); this.w.speed = 0; this.inside = !!s.house; this.t = 0; this.once = false; const c = this.clip = this.clipFor(s, r), post = this.posture(c); this.bench = c === 'sit_bench'; this.low = LOW.test(post) || this.bench || c === 'bath_sit' || c === 'sit'; this.stay = this.tour ? (this.tour.kind === 'play' ? rand(.6, 3.4) : this.tour.kind === 'lights' ? 1.8 : rand(4, 10)) : 1e9;
    const y = this.bench || c === 'fish_wait' && !s.anchor ? this.P.floor(s.pos.x, s.pos.z) ?? s.pos.y : s.pos.y + (s.house && this.low && post !== 'lie' ? .055 : 0), to = V(s.pos.x, y, s.pos.z); if (post === 'lie') { to.x += Math.sin(s.ry) * this.L.bedShift; to.z += Math.cos(s.ry) * this.L.bedShift; } if (this.d.bare && c !== 'bath_sit' && /bath/.test(r[3])) this.low = true;
    if (c === 'fish_wait' && !s.anchor && r[2] === 'upper') this.L.holeAt(s); this.w.want = s.ry; if (snap || !this.seen || !this.actor) { this.pos.copy(to); this.w.yaw = s.ry; this.slide = null; this.pose(0); return; }
    const A = this.actor.anim, sit = post === 'lie' ? 'lie_down' : this.bench ? 'bench_down' : this.low ? 'sit_down' : null, d = sit && A.has(sit) ? A.duration(sit) : flat(this.pos, to) > .15 ? .7 : .3; this.dress(null); if (sit && A.has(sit)) A.play(sit, { fade: .3, restart: true, loop: false }); else if (d > .5) A.play('idle', { fade: .3, loop: true }); this.slide = { p: this.pos.clone(), q: to, t: 0, d, end: () => this.pose(.4) };
  }
  posture(c) { return this.meta[c]?.posture ?? (c === 'sit' ? 'seiza' : 'stand'); }
  clipFor(s, r) {
    let c = r[4]; const kind = s.kind, p = this.posture(c); if (s.build) return 'pat'; if (this.tour) { const k = this.tour.kind; return k === 'play' ? choose(['jump_joy', 'throw_snow', 'idle', 'pat', 'throw_snow']) : k === 'lights' ? 'hang_up' : k === 'haul' ? (this.tour.n % 2 ? 'take_low' : 'idle_stretch') : c === 'carry_lantern' ? 'idle_look' : this.guard ? 'guard_stand' : 'idle_look'; }
    if (c === 'carry_wood' || c === 'carry_box' || c === 'carry_tray' || c === 'carry_bucket' || c === 'guard_walk' || c === 'carry_umbrella' || c === 'carry_lantern') return this.guard ? 'guard_stand' : 'idle_look'; if (c === 'run_play') return 'jump_joy';
    if (kind === 'bed') return p === 'lie' ? c : 'sleep_side'; if (kind === 'sit' && (p === 'stand' && !/bench|bath|fish|sit/.test(c))) return /tea|meal|hearth/.test(s.use) ? 'warm_sit' : 'sit_knees'; if (p === 'lie') return s.low ? 'sit' : 'sit_cross';
    if (s.house === null && !s.low && !s.anchor && /seiza|kneel/.test(p) && !/mat|sit/.test(r[3]) && !/pray|shamisen|biwa|draw|top/.test(c)) return /talk|laugh|clap/.test(c) ? 'talk2' : /warm|tend/.test(c) ? 'warm_hands' : 'idle_look'; return c;
  }
  /** starts the clip of the place one is at */
  pose(fade = .4) { if (!this.actor) return; const A = this.actor.anim, c = this.clip, m = this.meta[c]; this.busy = false; this.props(c); if (m?.upper) { A.play('idle', { fade, loop: true }); A.play(c, { layer: 'upper', fade, loop: true }); return; } if (A.upper) A.stopUpper(fade); const R = REST[c], loop = R ? false : m?.loop ?? true; if (!A.has(c)) return A.play('idle', { fade, loop: true }); A.play(c, { fade, loop, restart: !loop, from: loop ? rand(A.duration(c)) : 0 }); this.busy = !!R; this.t = 0; }

  // ------------------------------------------------------------------ frames
  /** nobody can see him: he slides along his route, faster than a walk */
  glide(dt) {
    if (this.slide) { const s = this.slide; this.slide = null; this.pos.copy(s.q); s.end?.(); } if (this.mood || this.talkT > 0) this.calm(true); if (this.mode === 'rise') this.mode = 'go'; if (this.mode === 'go') { this.goT += dt; let d = this.pace * 2.3 * dt, n = 0; while (d > 0 && this.route.length && n++ < 60) { const p = this.route[0], l = flat(this.pos, p); if (l <= d) { this.pos.set(p.x, p.y, p.z); d -= l; this.inside = !!p.room; this.route.shift(); } else { const k = d / l; this.w.yaw = this.w.want = yawTo(this.pos, p); this.pos.x += (p.x - this.pos.x) * k; this.pos.z += (p.z - this.pos.z) * k; this.pos.y += (p.y - this.pos.y) * k; d = 0; } } if (!this.route.length) { if (this.errand && this.spot) { this.errand = null; this.route = this.L.route(this.pos, null, this.spot, this); } else this.settle(true); } } else if (this.tour && (this.t += dt) > this.stay) this.done();
  }
  done() { if (this.spot?.lamp) this.L.light(this.spot.lamp, true); this.onward(); }
  /** enters the detailed world: feet on the ground, not inside a wall */
  wake() { this.detail = true; this.w.stop(); this.run = null; if (this.mode !== 'go') return; const y = stand(this.W, this.pos.x, this.pos.z, this.pos.y, .22, 1.4, 1.2); if (y !== null) this.pos.y = y; else { let k = 0; while (this.route.length > 1 && k++ < 6) { const p = this.route[0], q = stand(this.W, p.x, p.z, p.y, .22, 1.4, 1.2); if (q !== null) { this.pos.set(p.x, q, p.z); break; } this.route.shift(); } } if (this.route[0]) this.route[0].lazy = true; }
  sleep() { this.detail = false; this.keep(); this.w.stop(); this.w.speed = 0; this.shut(); }
  /** forgets the points that were already walked over */
  keep() { if (this.run && this.w.path) this.route.splice(0, Math.max(0, this.run.length - this.w.path.length)); this.run = null; }
  step(dt) {
    const w = this.w; if (this.slide) { const s = this.slide; s.t = Math.min(1, s.t + dt / s.d); const f = s.from ?? 0, k0 = clamp((s.t - f) / (1 - f), 0, 1), k = k0 * k0 * (3 - 2 * k0); this.pos.lerpVectors(s.p, s.q, k); w.yaw += wrap(w.want - w.yaw) * (1 - Math.exp(-5 * dt)); w.speed = 0; if (s.t >= 1) { this.slide = null; s.end?.(); } return; }
    if (this.mood) { this.feel(dt); return; } if (this.talkT > 0) { this.listen(dt); return; }
    if (this.mode === 'go') { this.goT += dt; if (this.wait > 0) { this.wait -= dt; w.speed = damp(w.speed, 0, 9, dt); w.yaw += wrap(w.want - w.yaw) * (1 - Math.exp(-6 * dt)); return; } if (!w.path && !w.job) this.feed(); if (this.mode !== 'go') return; const hurry = this.tour?.kind === 'play' ? 2.9 : this.errand ? 3.3 : this.L.storm && !this.inside ? 2.2 : this.pace; w.update(dt, w.path ? this.steer(dt, hurry) : 0); }
    else { if (!this.low) w.yaw += wrap(w.want - w.yaw) * (1 - Math.exp(-3.2 * dt)); w.speed = 0; this.t += dt; if (this.tour && this.t > this.stay) return this.done(); const A = this.actor?.anim; if (A && this.busy && REST[this.clip]) { const R = REST[this.clip]; if (!this.once) { if (A.current !== this.clip || A.top()?.done) { this.once = true; this.t = 0; this.gap = rand(R[1], R[2]); A.play(R[0], { fade: .4, loop: true }); } } else if (this.t > this.gap) { this.once = false; this.t = 0; A.play(this.clip, { fade: .3, restart: true, loop: false }); } } }
  }
  /** hands the next stretch to the walker */
  feed() {
    const R = this.route, w = this.w, p = R[0]; if (!p) { if (this.errand) { this.errand = null; const s = this.spot; this.route = s ? this.L.route(this.pos, null, s, this) : []; this.wait = 2; return; } return this.spot ? this.settle() : null; } const ok = n => good => { this.run = null; if (!good) return this.stuck(); R.splice(0, n); this.fails = 0; this.inside = !!p.room; };
    if (p.gate) { const d = p.gate.door, pass = () => { this.wait = 0; w.follow([V(p.x, p.y, p.z)], () => { R.shift(); this.fails = 0; this.inside = !!p.room; this.shut(); }, true); }; if (!d) return pass(); if (d.open < .7) { if (d.target !== 1) { this.opened = d; d.toggle(1); this.G.events.emit('door', { door: d, open: true }); } w.want = yawTo(this.pos, p); this.wait = .3; if ((p.tries = (p.tries ?? 0) + 1) < 8) return; } return pass(); }
    if (this.fails > 3) { this.L.stats.ghosts++; if (!this.seen || !this.L.watched(this)) { this.pos.set(p.x, p.y, p.z); this.fails = 0; R.shift(); this.inside = !!p.room; return; } w.follow([V(p.x, p.y, p.z)], () => { R.shift(); this.fails = 0; this.inside = !!p.room; }, true); return; }
    if (p.lazy || flat(this.pos, p) > 9 || this.fails) { const k = !p.room && this.fails > 1 && R.length > 2 && !R[1].gate && !R[2].gate ? 2 : 0; for (let j = 0; j < k; j++) if (!R[1].gate) R.shift(); const q = R[0]; return w.go(V(q.x, q.y, q.z), ok(1), { near: this.fails > 1 ? 1.1 : .5, max: q.room ? 1500 : 3600, r: .23, h: this.kid ? 1 : 1.4 }); }
    const run = []; for (const q of R) { if (q.gate || q.lazy || run.length > 9) break; const s = this.W.sample(q.x, q.z, 1) > .3 && q.sx !== undefined ? stand(this.W, q.sx, q.sz, q.y, .3, 1.4, .7) : null; run.push(s === null ? V(q.x, q.y, q.z) : V(q.sx, s, q.sz)); } this.run = R.slice(0, run.length); const n = run.length; w.follow(run, good => { const left = w.path?.length ?? 0; this.run = null; if (good) return ok(n)(true); R.splice(0, Math.max(0, n - Math.max(1, left))); this.stuck(); });
  }
  stuck() { this.fails++; this.L.stats.stuck++; if (this.route[0]) this.route[0].lazy = true; }
  shut() { const d = this.opened; if (!d) return; this.opened = null; if (this.L.inDoor(d, this)) { this.L.closing.push([d, 2]); return; } d.toggle(0); this.G.events.emit('door', { door: d, open: false }); }
  /** lets the others and the hero pass: speed to walk at, and a small step to the side */
  steer(dt, v) {
    const w = this.w, fx = Math.sin(w.yaw), fz = Math.cos(w.yaw), P = this.G.player; let side = 0, slow = 1; const see = (o, r) => { const dx = o.pos.x - this.pos.x, dz = o.pos.z - this.pos.z, d = Math.hypot(dx, dz); if (d > r || d < .01 || Math.abs(o.pos.y - this.pos.y) > 1.4) return; const a = (dx * fx + dz * fz) / d; if (a < .1) return; const s = dx * fz - dz * fx; side += (s >= -.02 ? -1 : 1) * (1 - d / r) * (.6 + a); if (d < .75 && a > .6) slow = Math.min(slow, .45); };
    for (const o of this.L.active) if (o !== this) see(o, 1.5); if (P && !P.dead) see(P, 2.1); if (!side || this.L.crowdOff) return v * slow; const k = clamp(side, -1, 1) * 1.05 * dt, x = this.pos.x + fz * k, z = this.pos.z - fx * k; if (!w.free && stand(this.W, x, z, this.pos.y, .24, 1.3, .35) !== null) { this.pos.x = x; this.pos.z = z; } return v * slow;
  }

  // ------------------------------------------------------------------ the hero
  say(text, time) { if (text) this.G.events.emit('talk', { npc: this, text, time }); }
  get asleep() { return this.mode === 'at' && this.posture(this.clip) === 'lie'; }
  talk(P) {
    if (this.talkT > this.talkD - 1.2 && this.talkT > 0) return; if (this.asleep || this.slide) return; const text = this.mood?.kind === 'scared' ? this.voice.draw('react') : this.voice.next({ night: this.L.night > .6, snow: this.L.snow > .3, inside: this.inside }); this.say(text); this.talkD = this.talkT = clamp(2.4 + text.length * .055, 3, 9); P.face?.(yawTo(P.pos, this.pos), .3); P.lookTarget = this; this.looker = P; if (this.mood) return; this.keep(); this.w.stop(); this.w.want = yawTo(this.pos, P.pos); this.state = 'talk';
    const A = this.actor?.anim; if (!A) return; const arms = this.arms(); if (this.low) { if (this.posture(this.clip) === 'seiza' || this.clip === 'sit') { this.props(null); A.play('sit', { fade: .4, loop: true }); A.play(choose(['sit_talk1', 'sit_talk2']), { layer: 'upper', fade: .5, loop: true }); } } else { A.play('idle', { fade: .35, loop: true }); if (!arms) A.play(choose(['talk', 'talk2', 'talk3']), { layer: 'upper', fade: .4, restart: true, loop: true }); }
  }
  listen(dt) { const P = this.looker, w = this.w; this.talkT -= dt; w.speed = damp(w.speed, 0, 9, dt); if (P && !this.low) w.want = yawTo(this.pos, P.pos); if (!this.low) w.yaw += wrap(w.want - w.yaw) * (1 - Math.exp(-5 * dt)); if (this.talkT <= 0 || (P && flat(P.pos, this.pos) > 5.5)) this.hush(); }
  hush() { this.talkT = 0; if (this.looker?.lookTarget === this) this.looker.lookTarget = null; this.looker = null; this.actor?.anim.stopUpper(.4); this.resume(); }
  /** back to what he was doing */
  resume() { this.state = this.mode; if (this.mode === 'at') { if (this.spot && flat(this.pos, this.spot.pos) > .7) { this.route = this.L.route(this.pos, this.inside ? this.spot.house : null, this.spot, this); this.mode = 'go'; this.low = false; return; } this.w.want = this.spot?.ry ?? this.w.yaw; this.pose(.5); this.dress(); } else { if (this.route[0]) this.route[0].lazy = true; this.dress(); } }
  /** kind: scared (stands back from a blade) | flee (runs from a fight) | hide (a child behind a grown-up) | warn (a guard speaks) | bow */
  feelNow(kind, o = {}) {
    if (this.mood?.kind === kind || this.asleep || this.slide || (this.bare && kind !== 'bow')) return false; if (this.talkT > 0) { this.talkT = 0; this.actor?.anim.stopUpper(.2); this.looker = null; } this.keep(); this.w.stop(); this.mood = { kind, t: 0, calm: 0, ...o }; this.state = kind; const A = this.actor?.anim; if (!A) return true;
    if (kind === 'bow') { this.mood.d = this.low ? A.duration('bow_sit') : A.duration('bow'); A.play(this.low ? 'bow_sit' : 'bow', { fade: .25, restart: true, loop: false }); return true; }
    this.props(null); if (kind === 'warn') { A.play('idle', { fade: .3, loop: true }); return true; } if (kind === 'hide') { this.low = false; return true; } if (this.low && kind === 'scared') { A.play(this.posture(this.clip) === 'seiza' ? 'sit' : A.current, { fade: .3, loop: true }); return true; } this.low = false; if (kind === 'scared') { this.dress(null); A.play('scared_back', { fade: .2, restart: true, loop: false }); } return true;
  }
  feel(dt) {
    const M = this.mood, w = this.w, P = this.G.player, A = this.actor?.anim, d = P ? flat(P.pos, this.pos) : 99; M.t += dt; const turn = to => { w.want = yawTo(this.pos, to); w.speed = 0; w.yaw += wrap(w.want - w.yaw) * (1 - Math.exp(-6 * dt)); };
    if (M.kind === 'bow') { if (M.at && !this.low) turn(M.at.pos); w.speed = 0; if (M.t > (M.d ?? 1.6)) this.calm(); return; }
    if (M.kind === 'warn') { const drawn = this.L.drawn; M.calm = drawn ? 0 : M.calm + dt; if (d > 2.9 && drawn && M.t < 40) { if (!w.path && !w.job && (M.n = (M.n ?? 0) - dt) < 0) { M.n = .8; w.go(P.pos.clone(), () => {}, { near: 2.3, max: 1500, r: .24 }); } w.update(dt, w.path ? this.steer(dt, d > 9 ? 3.2 : 1.6) : 0); } else { w.stop(); turn(P.pos); if (drawn && (M.say = (M.say ?? 0) - dt) < 0) { M.say = 14; this.say(this.voice.any('guard_warn')); } } if (M.calm > 1.4 || d > 34 || M.t > 60) { if (M.calm && d < 9 && M.say !== undefined) this.say(this.voice.any('sheathed')); this.calm(); } return; }
    if (M.kind === 'hide') { const g = M.behind, a = yawTo(P.pos, g.pos), to = t1.set(g.pos.x + Math.sin(a) * .55, g.pos.y, g.pos.z + Math.cos(a) * .55), l = flat(this.pos, to), k = Math.min(1, 2.4 * dt / Math.max(l, .01)); this.pos.x += (to.x - this.pos.x) * k; this.pos.z += (to.z - this.pos.z) * k; w.speed = l > .25 ? 2 : 0; if (l <= .25) turn(P.pos); if (A && l <= .25 && A.current !== 'hide_behind') A.play('hide_behind', { fade: .3, loop: true }); M.calm = this.L.drawn ? 0 : M.calm + dt; if (M.calm > 2 || !g.detail) this.calm(); return; }
    if (M.kind === 'scared') { M.calm = this.L.drawn && d < 12 ? 0 : M.calm + dt; if (!this.low) { turn(P.pos); if (A && A.current === 'scared_back' && A.top()?.done) A.play('scared', { fade: .3, loop: true }); if (A?.current === 'scared_back') { const k = -.55 * dt, x = this.pos.x + Math.sin(w.yaw) * k, z = this.pos.z + Math.cos(w.yaw) * k; if (stand(this.W, x, z, this.pos.y, .24, 1.3, .3) !== null) { this.pos.x = x; this.pos.z = z; } } if (d < 2.6 && M.t > 1.2 && this.L.drawn) { this.mood = null; return this.runFrom(P.pos, 6); } } if (M.calm > 1.6) { this.calm(); } return; }
    if (M.kind === 'flee') { if (w.path) { w.update(dt, this.steer(dt, this.kid ? 3.4 : this.d.age > 60 ? 2.1 : 3.6)); return; } w.speed = 0; if (M.from) turn(M.from); if (A && A.current !== 'scared' && w.speed < .1) { A.play('scared', { fade: .35, loop: true }); } if (this.L.fightNear(this.pos, 16) && M.t > 2) { this.mood = null; return this.runFrom(this.L.fight.pos, 12); } M.calm += dt; if (M.calm > (M.hold ?? 4) && !this.L.fightNear(this.pos, 34) && !(this.L.drawn && d < 8)) this.calm(); }
  }
  runFrom(from, dist = 11) {
    let best = null, bs = -1; const a = yawTo(from, this.pos), p = this.pos; for (let k = 0; k < 11; k++) { const b = a + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * .32; let y = p.y, d = 0, x = p.x, z = p.z; for (; d < dist; d += .55) { const nx = p.x + Math.sin(b) * (d + .55), nz = p.z + Math.cos(b) * (d + .55), n = stand(this.W, nx, nz, y, .25, 1.3, .5); if (n === null) break; y = n; x = nx; z = nz; } const s = d - Math.abs(wrap(b - a)) * 1.6; if (d > 1.5 && s > bs) { bs = s; best = V(x, y, z); } }
    if (this.low && this.spot?.near) this.pos.copy(this.spot.near); if (!best) return this.feelNow('scared'); if (!this.feelNow('flee', { from: from.clone(), hold: rand(3, 7) })) return; this.dress(null); this.w.follow([best], () => {}); return true;
  }
  calm(quiet = false) { const m = this.mood; this.mood = null; this.talkT = 0; if (quiet) { this.actor?.anim.stopUpper(0); if (this.mode === 'at' && this.spot) this.settle(true); return; } if (m) { this.w.stop(); this.resume(); } }

  // ------------------------------------------------------------------ the body
  attach() { if (this.actor || this.making) return; this.making = true; makePerson(this.G, this.d.look, { lod: 2 }).then(a => { this.making = false; if (!a) { this.L.missing.push(this.id); return; } this.actor = a; a.root.name = 'person_' + this.id; a.anim.onStep = f => this.footstep(f); this.own = a.spec.tool || null; this.show(false); this.refresh(); }).catch(e => { console.warn('[life]', this.id, e); }); }
  show(v) { if (this.on === v || !this.actor) return; this.on = v; this.actor.show(v); if (v) this.refresh(); else { this.drops(); this.uncover(); } }
  uncover() { this.cover?.removeFromParent(); this.cover = null; }
  /** the right clip at once, for a body that appears */
  refresh() { if (this.mode === 'at' && !this.mood) { if (this.slide) { this.pos.copy(this.slide.q); this.slide = null; } this.pose(0); } this.dress(); this.redraw = true; }
  /** what is in the hands: undefined = decide, null = nothing */
  dress(t) {
    const a = this.actor; if (!a) return; if (t === undefined) { const c = this.clip, out = !this.inside; if (this.mode === 'at' && !this.moving) { t = TOOL[c] ?? (this.guard && this.tour && out ? (this.L.night > .4 && r0(this) ? 'lantern' : 'spear') : null); if (!t && out && !this.low && !this.busy && this.L.snow > .32 && !this.kid && !this.guard && !/pray|warm|fish|cook|sweep/.test(c)) t = 'umbrella'; if (!t && this.own === 'staff' && !this.low && !this.busy) t = 'staff'; } else { const r = this.row?.[4]; t = this.tour?.kind === 'haul' || r === 'carry_bucket' ? TOOL[r] ?? null : this.guard ? (r0(this) && this.L.night > .4 || (this.L.night > .6 && this.i % 2) ? 'lantern' : 'spear') : !out || this.kid ? null : this.L.snow > .32 ? 'umbrella' : this.L.night > .55 ? 'lantern' : this.own; } }
    const wood = this.mode === 'go' && this.tour?.kind === 'haul' && /carry_wood|carry_box/.test(this.row?.[4]); a.hold(t); if (a.lod !== a.want) a.setLod(a.want); this.toolNode = t ? a.bones.weapon_R.getObjectByName('tool_' + t) : null; if (wood) this.props('carry_wood'); else if (this.mode === 'go') this.props(null); const A = a.anim, up = wood ? 'carry_wood' : this.arms(); if (this.talkT > 0) return; if (up && A.has(up)) { if (A.upper !== up) A.play(up, { layer: 'upper', fade: .35, loop: true }); } else if (A.upper && !this.meta[this.clip]?.upper) A.stopUpper(.35);
  }
  /** the way the arms carry what is held, over the legs of any clip */
  arms() { const t = this.actor?.tool; if (!t) return null; if (this.mode === 'at' && TOOL[this.clip] === t) return null; return { umbrella: 'carry_umbrella', lantern: 'carry_bucket', bucket: 'carry_bucket', spear: this.w.speed > .1 ? 'guard_walk' : 'guard_walk', staff: 'carry_broom', broom: 'carry_broom', tray: 'carry_tray', axe: 'carry_broom', baby: 'baby_hold' }[t] ?? null; }
  props(c) { if (this.propC === c) return; this.propC = c; this.drops(); if (!c || !this.actor || !PROP[c] || this.far > 20) { if (PROP[c]) this.propC = null; return; } const b = this.actor.bones; this.things = PROP[c].map((n, i) => n && this.L.prop(n, i ? b.hand_L : b.weapon_R, !!i)).filter(Boolean); this.actor.beat++; }
  drops() { for (const o of this.things ?? []) o.removeFromParent(); this.things = null; this.propC = null; }
  footstep(f) { if (this.far > 16 || this.w.speed < .3 || !this.on) return; const b = this.actor.bones[f ? 'foot_R' : 'foot_L'], pos = b ? V().setFromMatrixPosition(b.matrixWorld).setY(this.pos.y) : this.pos.clone(); this.G.events.emit('step', { pos, surface: surfaceOf(this.G, this.pos, this.W.col.ground(this.pos.x, this.pos.y, this.pos.z, .4, .6), this.W.roomAt(t1.copy(this.pos).setY(this.pos.y + .8))), speed: this.w.speed, run: this.w.speed > 2.4, who: this }); }
  draw(dt) {
    const a = this.actor, A = a.anim, w = this.w, h = a.bones.head, P = this.G.player, s = (a.spec.scale ?? 1); if (this.saved) { h.quaternion.copy(this.saved); this.saved = null; }
    if ((this.mode === 'go' || this.mood?.kind === 'flee' || this.mood?.kind === 'warn' || this.mood?.kind === 'hide') && !this.slide && this.mode !== 'rise') { const v = w.speed / s; if (v > .1) { const k = clamp((v - 1.9) / 1.2, 0, 1); A.blend('mv', k > 0 && k < 1 ? [{ name: 'walk', w: 1 - k }, { name: 'jog', w: k }] : [{ name: k ? 'jog' : 'walk', w: 1 }], { rate: (1 - k) * v / 1.4 + k * v / 2.4, fade: .28 }); this.still = 0; } else if ((this.still = (this.still ?? 0) + dt) > .18 && A.current === 'mv') A.play('idle', { fade: .35, loop: true }); }
    A.update(dt); if (this.toolNode === undefined || this.dressT === undefined || (this.dressT -= dt) < 0) { this.dressT = rand(.8, 1.6); if (!this.mood && !this.slide && this.talkT <= 0 && this.mode !== 'rise') this.dress(); if (this.mode === 'at' && !this.mood && this.talkT <= 0 && !this.slide && !this.busy) this.props(this.clip); }
    let y = 0, k = 0; if (this.far < 12 && P && !P.dead && !this.asleep) { const at = this.talkT > 0 || this.mood ? P : this.friend ?? P, d = flat(at.pos, this.pos), q = wrap(yawTo(this.pos, at.pos) - w.yaw); if (d < (at === P ? 5.5 : 3) && Math.abs(q) < 1.8 && !/pray|sweep|chop/.test(A.current)) { y = clamp(q, -1.1, 1.1); k = this.talkT > 0 ? .95 : .75; } } this.lookW = damp(this.lookW, k, 4, dt); this.lookY = damp(this.lookY, y, 6, dt);
    if (this.lookW > .03 && h) { this.saved = h.quaternion.clone(); L_Q.setFromAxisAngle(UP, this.lookY * this.lookW); h.parent.updateWorldMatrix(true, false); h.parent.matrixWorld.decompose(t1, L_P, t2); L_P2.copy(L_P).invert(); h.quaternion.premultiply(L_P).premultiply(L_Q).premultiply(L_P2); }
    a.root.position.copy(this.pos); a.root.rotation.y = w.yaw; a.flush(); if (this.asleep && !this.slide && !this.mood && this.spot?.kind === 'bed') this.cover ??= quilt(this.G, this.i, a.bones, this.spot.pos.y, s); else if (this.cover) this.uncover(); if (this.toolNode?.parent) { a.late(); this.toolNode.updateMatrixWorld(true); }
    this.target.pos.set(this.pos.x, this.pos.y + (this.low ? 1.0 : 1.35) * s, this.pos.z);
  }
}
import * as THREE from 'three';
const L_Q = new THREE.Quaternion(), L_P = new THREE.Quaternion(), L_P2 = new THREE.Quaternion(), UP = V(0, 1, 0);
