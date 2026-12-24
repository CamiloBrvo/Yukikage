// The training hall (G.dojo). It wakes up when the world has a dojo_a and stays null otherwise. docs/DOJO.md, "The training", tells what an integrator needs.
//
//  G.dojo.open()              the list of lessons (the master's E, or the drum)            G.dojo.begin(id)   a lesson or a duel at once            G.dojo.quit()   everything as it was
//  G.dojo.ses                 the exercise under way, or null: { def, phase, i (step), n (done), fails, slow }            G.dojo.data   { done: [ids], gifts: [ids], won, lost, fallen, told } kept in ui.save.data.dojo
//  event dojo{ phase: 'begin' | 'step' | 'done' | 'quit' | 'won' | 'lost' | 'touch', id }
//
// During an exercise the people of the lesson leave G.life and fight through G.combat with wooden swords (partner.js); a few methods of the running systems are covered on the instance and given back by quit(). No rule of the bandits or of the villagers changes.
import * as THREE from 'three';
import { V, clamp, rand, yawTo, flatDist, fwd } from '../combat/util.js';
import { levelOf } from '../combat/moves.js';
import { CAST } from '../life/people.js';
import { Kit, Straw, Log, Armour, Mat, Balls } from './posts.js';
import { Partner, apart } from './partner.js';
import { LESSONS, DUELS, GOOD, AGAIN, HELLO, NIGHT, POINTER, GIFTS } from './lessons.js';
import { Sheet } from './sheet.js';
import { Gifts, pole } from './gifts.js';
const PI = Math.PI, any = l => l[Math.floor(Math.random() * l.length)], NEAR = 45;
/** where things happen, in the axes of dojo.glb (y up, the front looks to +z): hero, partner and judge [x, z, yaw, the lens turned to the left by] ; keep: how far from `mid` one may walk before the lesson lets go ; ring: middle and half sizes */
const PLACES = {
  straw: { hero: [-4.5, 13.1, PI - .34], him: [-1.9, 12.3, -2.2], mid: [-3.9, 12], keep: 6.5, target: 'straw' }, armour: { hero: [-6.2, 12.5, PI, .3], him: [-8.1, 12.1, 2.2], mid: [-6.2, 11.6], keep: 6.5, target: 'armour' },
  hall: { hero: [0, 2, PI], him: [0, -.7, 0], mid: [0, .75], keep: 7.4, inside: true, ring: { x: 0, z: .75, hx: 5.4, hz: 4.3 } }, square: { hero: [5.3, 11.6, PI / 2], him: [8.3, 11.6, -PI / 2], judge: [6.6, 8.3, 0], mid: [6.6, 11.6], keep: 9, ring: { x: 6.6, z: 11.6, hx: 4.4, hz: 2.6 } },
  mats: { hero: [11.7, 8.1, PI, .15], him: [9.5, 7.2, 1.9], mid: [10.6, 4.6], keep: 8 }, balls: { hero: [3.3, 11.6, PI / 2], him: [9.9, 11.6, -PI / 2], judge: [6.6, 8.3, 0], mid: [6, 11.6], keep: 8.5 }, range: { hero: [-11.8, 13.2, PI], him: [-9.6, 13.0, -2.2], mid: [-11.8, 12.6], keep: 7 }, quiet: { hero: [0, 2.2, PI], him: [0, -1.4, 0], mid: [0, .75], keep: 7.4, inside: true },
};

class Dojo {
  constructor(G, obj) { Object.assign(this, { G, W: G.world, C: G.combat, obj, inv: obj.matrix.clone().invert(), ses: null, data_: null, timers: [], slowT: 0, stats: { ms: 0 }, undo: [], busy: false }); }
  async init() {
    const G = this.G, W = this.W, play = G.interact?.play; this.kit = new Kit(G); if (!await this.kit.load()) { console.warn('[dojo] dojo_props.glb is missing'); return null; } const A = n => W.anchors.find(a => a.obj === this.obj && a.name === n), spot = n => { const a = A(n), p = a.pos.clone(); for (const o of W.objects) if (/^dj_/.test(o.name) && flatDist(o.pos, p) < 1) play?.hide?.(o); return [p, a.ry]; };
    this.straw = new Straw(this, ...spot('anchor_dummy_1')); this.armour = new Armour(this, ...spot('anchor_dummy_2')); this.log = new Log(this, ...spot('anchor_dummy_3')); this.mats = [1, 2, 3].map(i => new Mat(this, ...spot('anchor_mat_' + i))); this.posts = [this.straw, this.armour, this.log, ...this.mats]; this.balls = new Balls(this); this.sheet = new Sheet(G); this.gifts = new Gifts(this); this.gifts.sync(this.data.gifts); this.pos = this.obj.pos;
    const d = A('anchor_drum').pos; this.drumAt = d; this.drum = G.interact?.add({ kind: 'drum', pos: d.clone().setY(d.y - .3), reach: 2.1, weight: -.3, own: this.obj, verb: 'Frapper le tambour', ok: () => !this.ses && !this.sheet.open, run: P => { P.face(yawTo(P.pos, d), .2); P.playAction?.('interact', { state: 'ground', move: 0 }); this.later(.32, () => { this.boom(); this.later(.5, () => this.open()); }); } });
    const save = G.ui?.save; if (save) { const clear = save.clear.bind(save); save.clear = () => { this.quit('reset', true); clear(); save.data.dojo = null; this.gifts.sync([]); }; }
    this.meet(); this.listen(); return this;
  }
  /** the present data, made again after a new game */
  get data() { const s = this.G.ui?.save?.data, o = s ? s.dojo ??= {} : this.data_ ??= {}; o.done ??= []; o.gifts ??= []; o.won ??= 0; o.lost ??= 0; return o; }
  save() { this.G.ui?.save?.write?.(); }
  // ------------------------------------------------------------------ small tools
  at(x, y, z) { return V(x, y, z).applyMatrix4(this.obj.matrix); } local(p) { return V().copy(p).applyMatrix4(this.inv); } dir(x, z) { return V(x, 0, z).transformDirection(this.obj.matrix); }
  floor(p) { return this.W.col.ground(p.x, p.y, p.z, .7, 4)?.point.y ?? this.W.height(p.x, p.z); }
  spot([x, z, yaw], inside) { const p = this.at(x, inside ? .9 : .5, z); p.y = this.W.col.ground(p.x, p.y, p.z, .5, 2)?.point.y ?? this.W.height(p.x, p.z); return [p, this.obj.ry + yaw]; }
  sound(name, pos, gain = 1, rate = 1) { this.G.audio?.play?.(name, { pos, gain, rate }); }
  boom() { this.sound('land_hard', this.drumAt, 1.3, .62); this.sound('hit_wood', this.drumAt, .5, .5); }
  /** wood on cloth: the sound and the dust of a touch */
  wood(p, dir, heavy) { this.C.emit('hit', { pos: p.clone(), surface: 'wood', heavy, target: null, dojo: true }); this.sound('cloth', p, .8); for (let i = 0; i < (heavy ? 9 : 6); i++) this.C.fx.add(2, p, V(rand(-1, 1), rand(-.2, .8), rand(-1, 1)).addScaledVector(dir, 1.2), rand(.07, .15), rand(.3, .55), [.8, .76, .68, .3], { g: .4, drag: 3.4 }); }
  later(t, fn) { this.timers.push([t, fn, this.ses]); }
  stick(kind) { if (kind === 'bokken') { const g = new THREE.Group(), b = this.kit.node('dj_bokken', true); if (b) g.add(b); return g; } return pole(kind); }
  say(text, who = this.master, time) { if (text) this.G.events.emit('talk', { npc: who, text, time }); }
  emit(phase, more) { this.G.events.emit('dojo', { phase, id: this.ses?.def.id, ...more }); }

  // ------------------------------------------------------------------ the household
  person(id) { const n = (this.G.life?.npcs ?? []).find(n => n.id === id); if (n) return n; const own = this.own ??= new Map(); if (!own.has(id)) { const d = CAST.find(c => c.id === id); if (!d) return null; own.set(id, { id, name: d.name, label: d.label, pos: this.at(0, 1, 0), alone: true, attach() { if (this.asked) return; this.asked = true; import('../life/people-kit.js').then(m => m.makePerson(D.G, d.look, { lod: 2 })).then(a => { this.actor = a; }); } }); const D = this; } return own.get(id); }
  /** E on the master opens the list; all his other words stay his */
  meet() { this.master = this.person('iwao'); const t = this.master?.target; if (!t) return; const run = t.run; const free = () => { const n = this.master; return !this.ses && !n.asleep && !n.slide && flatDist(n.pos, this.pos) < 26; }; const w = t.weight ?? -.1; Object.defineProperty(t, 'weight', { configurable: true, get: () => free() ? w - .9 : w }); t.verb = () => free() ? 'S’entraîner' : 'Parler'; t.run = P => { const n = this.master; if (!free()) return run(P); P.face?.(yawTo(P.pos, n.pos), .3); this.open(); }; }

  /** bandits about: he says so, instead of a drum that stays dumb */
  refuse() { if (this.G.now - (this.noT ?? -9) > 3) { this.noT = this.G.now; this.say('Des bandits. La leçon attendra.', this.master, 3); } return false; }
  asked() { const P = this.C.P, n = this.master; if (this.C.active && !this.ses && !P.dead && this.G.state === 'play' && this.G.input.hit('interact') && (flatDist(P.pos, this.drumAt) < 2.3 || (n && !n.asleep && flatDist(P.pos, n.pos) < 2.6)) && Math.abs(P.pos.y - this.pos.y) < 3) this.refuse(); }

  // ------------------------------------------------------------------ the list
  open(at = null, lost = false) {
    const G = this.G, P = this.C.P, d = this.data; if (this.C.active && !this.ses && !this.sheet.open) return this.refuse(); if (this.ses || this.busy || this.sheet.open || P.dead || this.C.active || G.state !== 'play') return false; P.cancelAction?.(); const bow = !!G.interact?.play?.hands?.can?.('bow'); d.noBow = !bow; const night = (G.sky?.hours ?? 12) < 4.6 || (G.sky?.hours ?? 12) > 21.4;
    const rows = [...LESSONS.filter(l => !l.bow || bow).map(l => ({ id: l.id, name: l.name, note: l.note, done: d.done.includes(l.id) })), ...DUELS.map((l, i) => { const shut = i > 0 && !d.done.includes(DUELS[i - 1].id); return { id: l.id, name: l.name, note: shut ? `D’abord ${DUELS[i - 1].name}.` : lost && l.id === at ? advice(d) ?? l.note : l.note, done: d.done.includes(l.id), shut, rule: !i }; })];
    // while the list is open the cross of the gamepad belongs to it: cross down would open the map as well
    let i = at ? rows.findIndex(r => r.id === at) + 1 : rows.findIndex(r => !r.done); if (i < 0 || i >= rows.length) i = 0; this.hold = { enabled: G.input.enabled, unlock: G.input.onUnlock }; G.input.enabled = false; G.input.onUnlock = () => {}; if (G.ui) G.ui.openMap = () => {}; G.input.unlock(); if (!at && (!this.hi || G.now - this.hi > 240)) { this.hi = G.now; this.say(night ? NIGHT : any(HELLO)); }
    const shut = () => { if (G.ui) delete G.ui.openMap; G.input.enabled = this.hold.enabled; G.input.onUnlock = this.hold.unlock; this.hold = null; G.input.pressed.clear(); if (G.state === 'play') G.input.lock(); }; this.shut = () => { this.sheet.hide(); shut(); };
    this.sheet.show('Le dojo', rows, r => { shut(); this.begin(r.id); }, shut, i); return true;
  }

  // ------------------------------------------------------------------ into an exercise
  async begin(id) {
    const G = this.G, C = this.C, P = C.P, def = [...LESSONS, ...DUELS].find(l => l.id === id); if (!def || this.ses || this.busy || P.dead || C.active) return false; const duel = DUELS.includes(def), at = PLACES[def.place], S = this.ses = { D: this, C, P, def, duel, at, ring: duel ? at.ring : null, phase: 'load', i: 0, n: 0, fails: 0, slow: 1, t: 0, rest: 0, all: 0, me: 0, him: 0, post: this[at.target] ?? null, miss: w => this.miss(w), gain: () => this.gain(1) }; const quit = () => this.ses !== S; G.input.enabled = false; this.emit('begin');
    const ids = [def.who ?? 'iwao', ...(at.judge && (def.who ?? 'iwao') !== 'iwao' ? ['iwao'] : [])], people = ids.map(i => this.person(i)).filter(Boolean); S.extra = this.inTheWay(at, people); people.push(...S.extra); try {
      this.lend(people); await Promise.all(people.map(n => Partner.body(n))); if (quit()) return false; S.cast = []; for (const n of people) { if (!n.actor) throw new Error('no body for ' + n.id); const e = new Partner(this, n, duel && n === people[0] ? def.sheet : {}); S.cast.push(e); await e.init(); if (quit()) return false; }
    } catch (e) { console.error('[dojo]', e); this.quit('error', true); return false; }
    await this.dip(() => { if (!quit()) this.set(S); }); return !quit();
  }
  dip(fn) { return new Promise(ok => { const ui = this.G.ui, go = () => { try { fn(); } catch (e) { console.error('[dojo]', e); this.quit('error', true); } ok(); }; if (!ui?.dip) return go(); let n = 0; const wait = () => ui.dipping && n++ < 80 ? setTimeout(wait, 30) : ui.dipping ? go() : ui.dip(go); wait(); }); }
  /** those who stand where the exercise takes place: they step aside and look on */
  inTheWay(at, busy) { const R = at.ring ?? (at.judge ? PLACES.square.ring : at.inside ? PLACES.hall.ring : null), y = this.pos.y; return (this.G.life?.npcs ?? []).filter(n => { if (busy.includes(n) || n.asleep || flatDist(n.pos, this.pos) > 24 || Math.abs(n.pos.y - y) > 2.5) return false; const l = this.local(n.pos); return (R && Math.abs(l.x - R.x) < R.hx + .9 && Math.abs(l.z - R.z) < R.hz + .9) || [at.hero, at.him].some(q => Math.hypot(l.x - q[0], l.z - q[1]) < 1.7); }).slice(0, 3); }
  aside(at, k) { if (at.inside) { const a = this.W.anchors.find(a => a.obj === this.obj && a.name === 'anchor_sit_' + (2 + k)); if (a) return [a.pos.clone().setY(this.floor(a.pos)), yawTo(a.pos, this.at(at.mid[0], 1, at.mid[1]))]; } return this.spot(at.judge ? [[4.4, 8.3, 0], [8.8, 8.3, 0], [2.9, 8.5, .4]][k] : [at.hero[0] + (k - 1) * 1.1, 15, PI], false); }
  /** takes these inhabitants out of the living village: one body, one master */
  lend(people) {
    const L = this.G.life; this.lent = people.map(n => { const i = L?.npcs.indexOf(n) ?? -1; if (i >= 0) { L.npcs.splice(i, 1); L.active = L.active.filter(o => o !== n); L.mid = L.mid?.filter(o => o !== n); n.keep(); n.w.stop(); n.shut(); n.mood = null; if (n.looker?.lookTarget === n) n.looker.lookTarget = null; n.talkT = 0; n.looker = null; n.slide = null; } if (n.target) n.target.enabled = false; return [n, i]; });
    if (!L) return; this.cover(L, 'feelings', () => {}); this.cover(L, 'fightNear', () => false); this.cover(L, 'intruder', () => {});
  }
  /** replaces a method on the instance only, until quit() */
  cover(o, name, fn) { const had = Object.prototype.hasOwnProperty.call(o, name), old = o[name]; o[name] = fn; this.undo.push(() => { if (had) o[name] = old; else delete o[name]; }); return old; }
  set(S) {
    const { G, C } = this, P = C.P, H = C.hero, def = S.def, play = G.interact?.play; play?.leave?.('dojo'); play?.hands?.set?.(); P.stand?.(true); P.cancelAction(); P.up?.finish(); H.drop();
    S.was = { armed: P.armed, health: P.health, stamina: P.stamina, stance: H.stance, posture: H.posture, zoom: P.camera.zoomTo, pitch: P.camPitch, day: G.sky?.dayLength, unlock: G.input.onUnlock, onHurt: P.onHurt, blood: H.blood, hat: P.hat };
    // the clock waits, blood and death stay outside, the level of the fight is the one of the exercise
    if (G.sky) G.sky.dayLength = 1e12; P.onHurt = (d, from, o) => this.hurt(d, from, o); this.cover(C.fx, 'ink', () => {}); this.cover(C, 'prompt', () => {}); G.events.emit('prompt', null); const emit = C.emit.bind(C); this.cover(C, 'emit', (n, d) => emit(n, n === 'hit' && d?.surface === 'flesh' ? { ...d, surface: 'wood', kill: false } : d)); Object.defineProperty(C, 'level', { configurable: true, get: () => this.level() }); this.undo.push(() => { delete C.level; });
    G.input.onUnlock = () => { if (G.state === 'play' && !G.test) this.quit('escape'); }; this.sheet.escape = () => this.quit('escape');
    this.guardKept(H); this.noTips(); const [p, y] = this.spot(S.at.hero, S.at.inside); S.home = p; S.yaw = y; P.teleport(p.x, p.y + .02, p.z, y); P.camYaw += S.at.hero[3] ?? 0; P.camPitch = .1; P.camera.zoomTo = 1; H.setStance('mid', true); P.health = P.maxHealth; P.stamina = 1; H.posture = 0; this.weapon(!!(def.armed || S.duel), !!(def.wood || S.duel)); if (S.at.inside) for (const d of this.obj.doors) if (/^door_[12]$/.test(d.name) && !d.target) d.toggle?.(1);
    S.cast.forEach((e, i) => { const x = S.extra.indexOf(e.person), [q, w] = x >= 0 ? this.aside(S.at, x) : this.spot(i ? S.at.judge : S.at.him, S.at.inside); e.stand(q, w); e.watch(); C.all.push(e); C.enemies.push(e); }); S.e = S.cast[0]; S.judge = S.cast[1] && !S.extra.includes(S.cast[1].person) ? S.cast[1] : S.e; if (S.duel) { S.mark = S.e.home.clone(); this.salute(); } else this.step(0); if (def.bow) { this.bow(true); if (play) { const snd = play.sound.bind(play); this.cover(play, 'sound', (n, ...r) => { if (n === 'bow_loose') { S.shot = 1.4; S.loosed = true; S.why = this.wide(S); } return snd(n, ...r); }); } } S.phase = S.duel ? 'salute' : 'run'; G.input.enabled = true; G.input.pressed.clear(); this.boom();
  }
  /** a blow pressed while the guard button is still down goes on: only a fresh press of the guard takes it back. For the time of an exercise; docs/DOJO.md "Patches" 1 does it for the whole game, then this may go */
  guardKept(H) { const P = this.C.P, old = this.cover(H, 'doGuard', (I, dt) => { const c = H.cut; if (c && !c.fixed && !H.guard && !I.hit('block') && !(P.action?.t >= c.next)) { H.guardT += dt; H.guardOff += dt; return; } old.call(H, I, dt); }); }
  /** the first-steps tips of the game wait until the exercise is over */
  noTips() { const h = this.G.ui?.hud; if (!h?.hints) return; const old = this.cover(h, 'hints', (...a) => { if (h.tip) return old.apply(h, a); if (h.hint._on) { h.hint._on = false; h.hint.classList.remove('on'); } }); }
  /** the hero's sword: in the hand or not, steel or wood. The steel blade is only hidden: the fight goes on measuring it, and the wooden one is as long */
  weapon(hand, wood) {
    const P = this.C.P, k = P.actor.katana; if (wood !== !!this.wooden) { if (wood) { this.wooden = this.stick('bokken'); this.hidden = []; k.traverse(o => { if (o.isMesh) { this.hidden.push([o, o.layers.mask]); o.layers.mask = 0; } }); k.add(this.wooden); } else { this.wooden.removeFromParent(); this.wooden = null; for (const [o, m] of this.hidden) o.layers.mask = m; } } if (hand !== P.armed) { P.up?.finish(); P.drawing = false; P.armed = hand; P.actor.setWeapon(hand); this.C.hero.blade.reset(); }
  }
  bow(v) { const H = this.G.interact?.play?.hands; if (!H) return; if (v) { const P = this.C.P; this.weapon(false, false); this.bowIt = H.spawn('bow', P.pos.clone(), P.yaw, { noTarget: true }); if (this.bowIt) H.give(this.bowIt); } else if (this.bowIt) { this.G.interact.play.leave?.('dojo'); H.forget(this.bowIt); this.bowIt = null; } }
  /** where the eye points, against the middle of the nearest target: metres to the right and upwards */
  aimed(all = true) { const c = this.G.camera, o = c.getWorldPosition(V()), f = c.getWorldDirection(V()); let b = null; for (const T of this.butts ??= [2, 1, 3].map(i => this.W.anchors.find(a => a.obj === this.obj && a.name === 'anchor_target_' + i)?.pos).filter(Boolean)) { const d = V().copy(T).sub(o), h = Math.hypot(d.x, d.z), a = Math.atan2(d.x, d.z), w = Math.atan2(Math.sin(a - Math.atan2(f.x, f.z)), Math.cos(a - Math.atan2(f.x, f.z))), v = Math.asin(f.y) - Math.atan2(d.y, h), q = { yaw: w, pitch: v, x: w * h, y: v * h }; if (!b || Math.hypot(q.x, q.y) < Math.hypot(b.x, b.y)) b = q; if (!all) break; } return b; }
  /** why this arrow will miss, in one sentence */
  wide(S) { const q = this.aimed(); if (S.pull > 4.6) return 'Trop attendu. Le bras tremble après trois secondes.'; if (!q || Math.hypot(q.x, q.y) < .4) return null; return Math.abs(q.x) > Math.abs(q.y) ? q.x > 0 ? 'Trop à droite.' : 'Trop à gauche.' : q.y > 0 ? 'Trop haut.' : 'Trop bas. Visez la paille.'; }
  /** until the player looks round himself, the eye rests on the middle target ; an arrow let go before the bow is bent gets its own word */
  archer(S, dt) {
    const I = this.G.input, P = S.P; if (I.mx || I.my || Math.abs(I.move.x) + Math.abs(I.move.y) > .3) S.hand = true; if (!S.hand) { const q = this.aimed(false); if (q) { const k = 1 - Math.exp(-14 * dt); P.camYaw += q.yaw * k; P.camPitch += q.pitch * k; } }
    if (I.is('attack')) { if (!S.pulling) { S.pulling = true; S.pull = 0; S.loosed = false; } S.pull += dt; } else if (S.pulling) { S.pulling = false; S.gone = .3; } if (S.gone > 0 && (S.gone -= dt) <= 0 && !S.loosed && !(S.shot > 0) && S.pull > .12) this.miss('Trop tôt. Bandez jusqu’au bout.');
  }
  level() { const S = this.ses, L = levelOf(this.G.settings), d = S?.def.level; return { ...L, hurt: 0, tokens: 1, health: 1, gap: 1, row: 1, more: 0, learn: 3, guard: 1, ...(d ?? { feint: 0, late: 0, wits: 0 }), window: Math.max(1, L.window) * (d ? d.window : (S?.def.window ?? 1.2) / (S?.slow ?? 1)) }; }

  /** everything back as it was. why: 'done' | 'escape' | 'walk' | 'danger' | 'reset' ... */
  quit(why = 'quit', now = false) {
    const S = this.ses; if (!S) return false; const { G, C } = this, P = C.P, H = C.hero; if (!['done', 'won', 'lost'].includes(why)) this.emit('quit', { why }); this.ses = null; this.timers = []; this.sheet.quiet(); this.sheet.noScore(); this.sheet.escape = null; if (S.def.bow) this.bow(false); this.balls.clear(); this.armour.fierce = false;
    try { S.steps?.end?.(S); } catch (e) { console.error('[dojo]', e); } const w = S.was; if (w) { P.cancelAction(); H.drop(); if (H.noto.on) H.noto.break(); P.up?.finish(); this.weapon(w.armed, false); H.setStance(w.stance, true); P.lockTarget = null; Object.assign(P, { health: w.health, stamina: w.stamina, onHurt: w.onHurt, fighting: false }); H.posture = w.posture; H.riposteT = H.counterT = 0; H.riposteE = H.counterE = null; H.engage = 0; H.blood = w.blood; H.lockWait = 0; P.camera.zoomTo = w.zoom; P.camPitch = w.pitch; if (G.sky) G.sky.dayLength = w.day; G.input.onUnlock = w.unlock; C.stopT = C.slowT = 0; G.timeScale = 1; }
    for (const u of this.undo.splice(0).reverse()) u(); for (const e of S.cast ?? []) try { e.leave(); } catch (x) { console.error('[dojo]', x); } const L = G.life; for (const [n, i] of (this.lent ?? []).reverse()) { if (n.alone) { n.actor?.show(false); continue; } if (i < 0) continue; L.npcs.splice(Math.min(i, L.npcs.length), 0, n); n.acc = 0; n.on = n.actor ? !!n.actor.root.parent : n.on; n.mode = 'at'; n.low = false; n.busy = false; n.inside = !!L.houseAt(n.pos); n.propC = null; n.detail = n.seen = true; L.active.push(n); if (S.cast?.some(e => e.person === n)) n.resume(); else { n.on = null; n.row = null; } } this.lent = null;
    if (C.active && !C.enemies.some(e => e.aware && e.far < 30)) { C.active = false; C.emit('combat', { on: false }); C.calm = 9; if (H.noto) H.noto.tipT = 0; } C.shown = null; G.input.enabled = true; if (why === 'escape' && G.state === 'play' && !G.input.locked) G.input.lock(); if (now) this.sheet.hide(); this.mats.forEach(m => { if (m.cut) this.later(9, () => m.renew()); }); return true;
  }

  // ------------------------------------------------------------------ a lesson
  step(i) { const S = this.ses, s = S.steps = S.def.steps[i]; Object.assign(S, { i, n: 0, fails: 0, slow: S.slow < 1 ? Math.min(1, S.slow + .1) : 1, useless: 0, t: 0, rest: 0, over: false, moved: 0 }); s.start?.(S); if (S.e.state === 'fight') S.e.cd = 2.4; this.say(s.say); if (s.demo) this.later(.7, () => this.show()); this.emit('step', { i }); }
  /** the master does the gesture himself, without haste */
  show() { const S = this.ses, e = S?.judge, c = S?.steps?.demo; if (!c || !e || e.act || S.rest || !e.anim.has(c) || flatDist(e.pos, S.P.pos) < 1.2) return; const watch = e.state === 'watch'; if (watch) e.setArmed(true); e.do(c, { fade: .22, speed: .72, onEnd: () => { if (watch && e.state === 'watch') e.setArmed(false); } }); }
  gain(v) { const S = this.ses; if (!S || S.rest || S.over || S.phase !== 'run') return; const max = S.steps.n ?? 1, n = v.n ?? S.n + v; if (n <= 0 || n === S.n) return; S.n = Math.min(max, n); this.sound('bamboo', S.P.pos, .4, 1.35 + S.n * .07); this.line(S); if (S.n < max) return; S.over = true; S.rest = 1.7; S.judge.nod(); this.sheet.good(true); if (S.i < S.def.steps.length - 1) this.say(any(GOOD), this.master, 1.4); }
  miss(why) { const S = this.ses; if (!S || S.rest || S.phase !== 'run' || S.t - (S.missT ?? -9) < .8 && S.missI === S.i) return; S.missT = S.t; S.missI = S.i; S.fails++; S.slow = Math.max(.58, S.slow * .88); this.say(why ?? any(AGAIN), this.master, 2.6); if (S.fails % 2 === 0) this.later(.5, () => this.show()); if (S.e.state === 'fight') S.e.cd = Math.max(S.e.cd, 1.6); }
  /** something happened in the exercise: the step decides what it is worth */
  happen(name, d = {}) {
    const S = this.ses; if (!S) return; if (S.duel) return this.point(name, d); if (S.phase !== 'run' || S.rest) return; const f = S.steps.on[name]; if (!f && !/^(guarded|touch)$/.test(name)) return; const r = f?.(d, S); if (!r && S.steps.vain && /^(guarded|touch)$/.test(name) && !/^(counter|riposte|finisher|heavy|kick)/.test(d.id ?? '')) return this.vain(); if (Array.isArray(r)) return this.miss(r[1]); if (r === -1) return this.miss(); if (r) this.gain(r);
  }
  /** blows that this step does not ask for: after three of them he says what he wants, without slowing down or stopping */
  vain() { const S = this.ses; S.useless = (S.useless ?? 0) + 1; if (S.useless < 3 || S.all - (S.vainT ?? -9) < 4) return; S.useless = 0; S.vainT = S.all; S.fails++; this.say(S.steps.vain, this.master, 2.6); }
  line(S) { const s = S.steps, f = v => typeof v === 'function' ? v(S) : v; this.sheet.tell(f(s.keys), f(s.text), S.n, s.n ?? 1, S.all < 9); }
  finish() {
    const S = this.ses, d = this.data, first = !d.done.includes(S.def.id); S.phase = 'bow'; S.rest = 0; S.wait = 3.2; if (first) d.done.push(S.def.id); S.e.watch(); S.P.lockTarget = null; if (S.def.bow) this.bow(false); this.bows(); this.say(S.def.last, this.master, 3.2); this.gift(); this.boom(); this.sheet.quiet(); this.emit('done'); this.save();
  }
  /** one new thing at a time, if it has been earned */
  gift() { const d = this.data, S = this.ses, g = GIFTS.find(g => !d.gifts.includes(g.id) && g.test(d)); if (!g) return; d.gifts.push(g.id); this.later(3.3, () => { this.say(g.say, this.master, 5.5); this.G.events.emit('toast', { text: g.text }); this.gifts.sync(d.gifts); }); S.wait += 5.6; }
  bows() { const S = this.ses, P = S.P; P.face(yawTo(P.pos, S.e.pos), .3); this.later(.35, () => { if (P.armed && S.duel === false && !S.was.armed) this.weapon(false, !!this.wooden); P.playAction('bow', { state: 'ground', move: 0, fade: .25 }); S.e.do('bow', { fade: .25 }); }); }

  // ------------------------------------------------------------------ a duel: salute, three touches, salute
  salute() { const S = this.ses; S.wait = 3.1; this.say(S.def.hello, S.e.person, 3); this.sheet.touches(S.e.person.label, 0, 0); this.bows(); }
  fightOn() { const S = this.ses; S.phase = 'fight'; S.hush = 0; S.e.rise(null); S.e.cd = rand(.7, 1.3); S.P.lockTarget = S.e; }
  point(name, d) {
    const S = this.ses; if (S.phase !== 'fight') return; if (name === 'touch' && d.e === S.e) this.touch(true); else if (name === 'struck') this.touch(false); else if (name === 'out') d.e === 'hero' && !S.strayed ? this.stray() : this.touch(d.e !== 'hero', true);
  }
  /** the first step over the edge costs nothing */
  stray() { const S = this.ses; S.strayed = true; this.say('Vous êtes sorti. La prochaine fois, c’est une touche.', this.master, 3); this.halt(S, 'pause', .9, true); this.emit('stray'); }
  halt(S, phase, wait, out) { S.e.mute = true; S.phase = phase; S.wait = wait; S.out = out; S.e.drill = apart(S.mark); S.apart = 0; S.e.plan = []; S.e.pause = 0; }
  touch(mine, out = false) {
    const S = this.ses; mine ? S.me++ : S.him++; this.sheet.touches(S.e.person.label, S.me, S.him); this.emit('touch', { me: S.me, him: S.him, out }); S.judge.nod(); this.sound('clap', S.judge.pos, .9); if (out) this.say(mine ? 'Hors du carré.' : 'Vous êtes sorti du carré.', this.master, 2); const end = S.me >= 3 || S.him >= 3; this.halt(S, end ? 'last' : 'pause', end ? 1.5 : out ? .9 : 1.9, out); if (S.def.rage && S.me + S.him >= 2 && S.e.phase === 1 && !end) S.angry = true;
  }
  won() {
    const S = this.ses, d = this.data, win = S.me >= 3, first = win && !d.done.includes(S.def.id); S.phase = 'bow'; S.wait = 3.6; S.win = win; win ? d.won++ : d.lost++; if (first) d.done.push(S.def.id); S.e.watch(); S.P.lockTarget = null; this.bows(); this.say(win ? S.def.win : S.def.lose, S.e.person, 3.6); if (win) this.gift(); this.boom(); this.emit(win ? 'won' : 'lost', { me: S.me, him: S.him }); this.save();
  }
  /** one word before the edge, which lies behind the camera when one steps back */
  edge(S) { const l = this.local(S.P.pos), R = S.ring, m = Math.min(R.hx - Math.abs(l.x - R.x), R.hz - Math.abs(l.z - R.z)) + .3; if (m > 1.9) S.near = false; else if (m < 1.35 && !S.near && S.all - (S.edgeT ?? -9) > 5) { S.near = true; S.edgeT = S.all; this.say('Le bord.', this.master, 1.4); } }
  duel(dt) {
    const S = this.ses; if (S.phase === 'fight') { this.edge(S); for (const [who, p] of [['hero', S.P.pos], ['him', S.e.pos]]) { const l = this.local(p), R = S.ring; if (Math.abs(l.x - R.x) > R.hx + .3 || Math.abs(l.z - R.z) > R.hz + .3) { this.happen('out', { e: who }); break; } } if (S.phase === 'fight' && !S.P.lockTarget && S.t < 1) S.P.lockTarget = S.e; return; }
    if ((S.wait -= dt) > 0) return; if (S.phase === 'pause' && !S.out && flatDist(S.P.pos, S.e.pos) < 2.5) { if ((S.apart += dt) < 1.6) return; S.out = true; } if (S.phase === 'salute') { this.say('Trois touches. Commencez.', this.master, 2.2); this.weapon(true, true); return this.fightOn(); }
    if (S.phase === 'pause') { if (S.out) { S.out = false; S.wait = 9; const back = () => { if (this.ses !== S) return; S.P.teleport(S.home.x, S.home.y + .02, S.home.z, S.yaw); S.e.pos.copy(S.mark); S.e.yaw = S.e.wantYaw = yawTo(S.mark, S.home); S.e.act = null; S.wait = .7; }; this.dip(back); return; } this.fightOn(); if (S.angry) { S.angry = false; S.e.rage(); } return; }
    if (S.phase === 'last') this.won();
  }

  // ------------------------------------------------------------------ what the hero receives
  hurt(d, from, o) { const S = this.ses; if (!S || !from || !['blade', 'kick', 'grab'].includes(o?.type)) return undefined; const e = S.cast?.find(e => e.pos.distanceTo(from) < .2); if (!e) return undefined; if (S.rest || !['run', 'fight'].includes(S.phase)) return false; this.bump(from, o.type !== 'blade'); this.happen('struck', { e, type: o.type }); return false; }
  /** a touch received: the body feels it, health does not */
  bump(from, heavy, soft = false) { const C = this.C, P = C.P, H = C.hero, f = fwd(yawTo(from, P.pos)); H.load = null; H.cut = null; H.trail = false; H.combo = 0; H.buf = null; H.setGuard(false); P.playAction('hit_f', { state: 'hurt', fade: .06, until: .25, speed: soft ? 1.4 : 1 }); P.push.addScaledVector(f, soft ? 1 : heavy ? 4 : 2.4); P.invT = Math.max(P.invT ?? 0, soft ? .2 : .7); if (!soft) { this.wood(V(P.pos.x, P.pos.y + 1.15, P.pos.z).addScaledVector(f, -.2), f, heavy); C.stop(.06); C.shake(.1); } }

  // ------------------------------------------------------------------ events of the game
  listen() {
    const E = this.G.events, C = this.C; E.on('hit', d => { const p = d.target?.post; if (!p) return; const c = C.hero.cut, id = c?.id ?? ''; p.struck(id, !!d.heavy, !!c?.tired); if (this.ses) this.happen('post', { post: p, id, heavy: d.heavy }); });
    E.on('parry', d => { if (d.enemy?.dojo) this.happen('parry', d); }); E.on('block', d => { if (d.who === C.P && this.ses?.e) { this.ses.e.landed = true; this.happen('block', d); } }); E.on('stance', d => this.happen('stance', d)); E.on('draw', d => { if (!d.who) this.happen('draw', d); }); E.on('sheathe', d => { if (!d.who) this.happen('sheathe', d); }); E.on('noto', d => this.happen('noto', d)); E.on('swing', d => { if (d.who === C.P && !d.kick) this.happen('cut', d); });
    E.on('act', d => { const S = this.ses; if (d.id === 'arc' && S?.def.bow && typeof d.data?.off === 'number') { S.shot = 0; this.happen('arrow', { hit: true, off: d.data.off }); } });
    E.on('death', () => { const d = this.data; if (this.ses) this.quit('death'); else if (!d.told && !d.done.length) d.fallen = true; }); E.on('state', ({ to }) => { this.sheet.veil(to !== 'play'); if (to === 'title' || to === 'dead') { if (this.hold) this.shut(); this.quit(to, true); } else if (to === 'pause' && this.ses && this.G.input.usingPad && !this.G.ui?.wantMap) setTimeout(() => { if (this.ses && this.G.state === 'pause') { this.quit('escape'); this.G.resume(); } }, 0); });
  }
  /** after the first fall elsewhere, the next villager one speaks to knows about it */
  hint() { const d = this.data, L = this.G.life; if (!d.fallen || d.told || !L) { if (this.told) this.untell(); return; } for (const n of L.active) if (!n.kid && n.d.home !== 'dojo' && !(this.told ??= new Map()).has(n)) { this.told.set(n, n.voice); const v = Object.create(n.voice); v.next = () => { d.told = true; this.untell(); this.save(); return POINTER; }; n.voice = v; } }
  untell() { for (const [n, v] of this.told ?? []) n.voice = v; this.told = null; }

  // ------------------------------------------------------------------ frame
  update(dt) {
    const t0 = performance.now(), P = this.C?.P; if (!P) return; if (this.timers.length) for (const t of this.timers.slice()) if ((t[0] -= dt) <= 0) { const i = this.timers.indexOf(t); if (i >= 0) { this.timers.splice(i, 1); if (!t[2] || t[2] === this.ses) t[1](); } }
    if (this.near && this.C.active) this.asked(); if (this.sheet.open) { this.sheet.pads(); if (this.C.active && this.hold) this.shut(); } if ((this.slowT -= dt) < 0) { this.slowT = 1; this.near = flatDist(P.pos, this.pos) < NEAR; this.hint(); } if (this.near) for (const p of this.posts) p.update(dt); if (this.balls.list.length) this.balls.update(dt); if (this.ses) this.run(dt); const ms = performance.now() - t0; this.stats.ms += (ms - this.stats.ms) * .05;
  }
  run(dt) {
    const S = this.ses, P = S.P, H = S.C.hero; if (S.phase === 'load') return; S.t += dt; S.all += dt; H.blood = false; H.noto.quiet = 0; H.noto.tipT = 0; if (!S.duel) H.lockWait = 1; P.health = P.maxHealth;
    if (S.C.enemies.some(e => !e.dojo && e.aware && e.far < 25)) { this.refuse(); return this.quit('danger'); } const l = this.local(P.pos); if (S.phase !== 'pause' && Math.hypot(l.x - S.at.mid[0], l.z - S.at.mid[1]) > S.at.keep) { if (S.phase === 'fight') return this.happen('out', { e: 'hero' }); this.say('La porte reste ouverte.', this.master, 2.4); return this.quit('walk'); }
    if (S.phase === 'bow') { if ((S.wait -= dt) <= 0) { const id = S.def.id, why = S.duel ? S.win ? 'won' : 'lost' : 'done'; this.quit(why); this.open(id, S.duel && !S.win); } return; } if (S.duel) return this.duel(dt);
    if (S.shot > 0 && (S.shot -= dt) <= 0) this.happen('arrow', { hit: false, why: S.why }); if (S.def.bow) this.archer(S, dt); const s = S.steps; if (S.rest > 0) { if ((S.rest -= dt) <= 0) { this.sheet.good(false); s.end?.(S); const e = S.e; if (e.state === 'fight') { e.stopBlow(); if (e.act && !e.broken) e.act = null; } if (S.i + 1 < S.def.steps.length) this.step(S.i + 1); else this.finish(); } return; } s.tick?.(S, dt); if (this.ses !== S || S.phase !== 'run') return;
    this.line(S);
  }
}

/** after a lost duel: the lesson that would have helped, if it has not been done */
function advice(d) { const l = ['garde', 'esquive', 'riposte'].map(i => LESSONS.find(l => l.id === i)).find(l => !d.done.includes(l.id)); return l ? `Encore ? « ${l.name} » vous aiderait.` : null; }

export async function create(G) { const o = G.combat?.hero && G.world?.objects.find(o => o.name === 'dojo_a'); return o ? new Dojo(G, o).init() : null; }
