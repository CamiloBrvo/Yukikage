// The player's sword: chain of cuts and its branches, charged blows, three stances, kick, snow in the eyes, fast draw, guard, deflection, riposte, side steps, blade lock, finishers, aim assist and lock-on. Numbers in moves.js, putting the sword away in noto.js.
//
// CONTROLS  attack: chain (hold the third: thrust ; forward right after a dodge: run through ; sword in the scabbard and standing: hold, release = iai) ; heavy: hold to charge, third of a chain: rising cut that opens a guard, at a run or in the air: leap
//           block: guard, raised at the last moment it turns the blow aside ; block + heavy or 'kick' ; 'stance' ; 'snow'. After a perfect parry or dodge, attack = riposte or counter
// 'stance', 'kick' and 'snow' are not in core/input.js: this file listens to X, Q (physical: A on a French keyboard) and G itself.
import { V, clamp, damp, wrap, sm, rand, yawTo, flatDist, fwd, timing, lunge, glide, homing, pick, rootAt, Blade } from './util.js';
import { Quaternion } from 'three';
import { MOVES, STANCES, ORDER, POSES } from './moves.js';
import { addClips } from '../player/actor.js';
import { Noto } from './noto.js';
export const PARRY = .18, KEYS = { KeyX: 'stance', KeyQ: 'kick', KeyG: 'snow' };
const FINS = { fin1: 1.62, fin2: 1.66, fin3: 1.9, fin4: 1.18 }, BUF = .46;

export class Hero {
  constructor(C) { this.C = C; this.G = C.G; this.P = C.P; this.ribbon = C.fx.ribbon(); this.buf = null; this.combo = 0; this.comboT = 0; this.cut = null; this.guard = false; this.guardT = 9; this.guardOff = 9; this.engage = 0; this.hint = null; this.flick = 0; this.kill = null; this.stances = STANCES; this.stance = 'mid'; this.stanceT = 0; this.posture = 0; this.postT = 0; this.held = {}; this.load = null; this.riposteT = this.counterT = 0; this.dodgeT = 9; this.rollT = 9; this.snowT = 0; this.lockE = null; this.lockT = 0; this.lockWait = 0; this.perfect = false; this.lastFin = ''; this.spent = false; this.slump = this.airWait = this.puff = 0; }
  async init() {
    const { P, G } = this, A = P.anim; await addClips(P.actor, 'anims_combat'); this.blade = new Blade(P.actor.katana); this.noto = new Noto(this); this.poses = {};
    for (const s of ORDER) { const set = STANCES[s].set; this.poses[s] = POSES.map(n => { const src = set ? `${set}_${n}` : 'c_' + n, c = A.clips.get(src); return c ? { n: 'c_' + n, meta: A.meta[src], v: [0, 1].map(() => ({ lo: c.lo.clone(), hi: c.hi.clone(), dur: c.dur })) } : null; }).filter(Boolean); }
    const roll = P.tryDodge.bind(P); P.tryDodge = () => this.dodge(roll); P.sheathe = () => this.noto.start();
    addEventListener('keydown', e => { const a = KEYS[e.code]; if (a && !e.repeat && !e.metaKey && !e.ctrlKey) G.input.press(a); }); addEventListener('keyup', e => { const a = KEYS[e.code]; if (a) G.input.release(a); }); return this;
  }
  get S() { return STANCES[this.stance]; }
  update(dt) {
    const { P, C, G } = this, I = G.input; this.comboT += dt; this.dodgeT += dt; this.rollT = P.roll ? 0 : this.rollT + dt; for (const k of ['engage', 'stanceT', 'riposteT', 'counterT', 'snowT', 'lockWait', 'airWait']) this[k] = Math.max(0, this[k] - dt); if ((this.postT -= dt) <= 0) this.posture = Math.max(0, this.posture - dt * (this.guard ? .05 : .3)); this.breath(dt); if (this.buf && (this.buf.t -= dt) <= 0) this.buf = null; if (P.dead) { this.drop(); return; }
    for (const k of ['attack', 'heavy']) this.held[k] = I.is(k) ? (this.held[k] ?? 0) + dt : 0; const push = (kind, t = BUF) => { this.buf = { kind, t }; };
    if (I.hit('attack')) push('light'); if (I.hit('heavy')) push(I.is('block') ? 'kick' : 'heavy'); if (I.hit('kick')) push('kick'); if (I.hit('snow') && this.snowT <= 0) push('snow'); if (I.hit('lock')) this.toggleLock(); if (I.hit('stance')) this.wish = .5; if (this.wish > 0) { this.wish -= dt; if (this.stanceT <= 0 && !this.cut?.fixed) { this.wish = 0; this.setStance(ORDER[(ORDER.indexOf(this.stance) + 1) % 3]); } } this.pads(dt);
    if (this.noto.on && (this.buf || I.hit('block') || I.hit('dodge') || (I.hit('jump') && this.noto.up.act))) { this.noto.break(); } this.lock(dt); if (this.lockE) return this.stepLock(dt, I);
    this.hint = this.opportunity(); const c = this.cut; if (c && I.hit('dodge') && !c.fixed && (c.stage < 1 || c.stage > 2)) P.cancelAction?.();   // the player module still holds the dodge in its own buffer
    if (this.load) this.stepLoad(dt, I); else if (c?.id === 'cut3' && c.stage < 1 && !c.from3 && this.held.attack > .2 && this.S.set === null) this.launch('thrust', c.target, .12);
    this.fly(dt); this.doGuard(I, dt); if (this.buf && this.ready()) { const b = this.buf; this.buf = null; this.attack(b.kind); } this.turnRoot(); P.fighting = C.active || this.engage > 0;
  }
  /** a click on the left stick changes the stance, holding it throws snow */
  pads(dt) { const g = navigator.getGamepads?.().find(p => p?.connected), b = !!g?.buttons[10]?.pressed; if (b) { this.l3 = (this.l3 ?? 0) + dt; if (this.l3 > .3 && this.l3 - dt <= .3 && this.snowT <= 0) this.buf = { kind: 'snow', t: BUF }; } else { if (this.l3 > 0 && this.l3 <= .3) this.wish = .5; this.l3 = 0; } }
  drop() { this.spent = false; this.airWait = 0; this.cut = null; this.kill = null; this.buf = null; this.load = null; this.riposteT = this.counterT = 0; if (this.lockE) this.endLock(); if (this.guard) this.setGuard(false); }
  ready() { const { P } = this, s = P.state; if (P.script || P.seat || P.room?.none || this.load) return false; if (P.roll) return this.counterT > 0; if (this.cut) return !this.cut.fixed && P.action && P.action.t >= this.cut.next; if (this.hint?.type === 'drop') return !P.busy; if (P.busy) return (this.counterT > 0 && P.actionState === 'roll') || P.actionState === 'block' || (P.action && P.action.t > (P.action.until ?? 9)); return s === 'ground' || s === 'block' || (s === 'air' && P.armed && !this.leapt && this.airWait <= 0 && P.airT > .12); }
  /** an empty bar: no new cut, kick or leap before a quarter of it is back. The bar does not fill while a cut is under way */
  breath(dt) { const { P, C, cut } = this; if (cut && !cut.fixed && cut.handle && cut.handle.t < cut.next) P.staminaT = Math.max(P.staminaT ?? 0, .25); if (!this.spent && P.stamina <= .015 && !P.dead) { this.spent = true; C.emit('tired', { on: true, pos: P.pos.clone() }); } else if (this.spent && P.stamina >= .24) { this.spent = false; C.emit('tired', { on: false }); } }
  /** out of breath: bent over the sword, the chest heaving, white puffs in the cold. On top of the clip, undone by Pose.restore */
  pant(dt) {
    const { P, C } = this, b = P.actor.bones, on = this.spent && !P.dead && !P.climbing && !P.inWater && !P.script && !P.roll && (!this.cut || (!this.cut.fixed && this.cut.handle?.t > this.cut.next + .1)); this.slump = damp(this.slump, on ? 1 : 0, on ? 6 : 9, dt); if (this.slump < .02 || !P.pose?.spin || !b.spine2) return; const s = this.slump, h = Math.sin(C.time * 8.5), r = V(Math.cos(P.yaw), 0, -Math.sin(P.yaw)), turn = (n, a) => b[n] && P.pose.spin(b[n], new Quaternion().setFromAxisAngle(r, a * s));
    turn('spine2', .40 + .045 * h); turn('chest', .24 + .06 * h); turn('neck', -.08); turn('head', .02 - .04 * h); if ((this.puff -= dt) <= 0 && on) { this.puff = .74; const m = b.head.getWorldPosition(V()).addScaledVector(fwd(P.yaw), .17); for (let i = 0; i < 4; i++) C.fx.add(2, m, fwd(P.yaw).multiplyScalar(rand(.5, 1)).add(V(0, rand(-.1, .15), 0)), rand(.09, .17), rand(.55, .9), [.86, .92, 1, .38], { drag: 2.2 }); }
  }
  /** a cut out of a jump: the flight is bent towards the target, 1.8 m at the most */
  fly(dt) {
    const { P, cut } = this, F = cut?.fly, h = cut?.handle; if (!F || !h || h.done) return; const e = cut.target, left = (F.at - h.t) / h.speed; if (left <= 0 || !e || e.dead) { if (P.state === 'air') { P.vel.x *= Math.exp(-14 * dt); P.vel.z *= Math.exp(-14 * dt); } return; }
    const d = flatDist(e.pos, P.pos) - F.near, v = clamp(d / Math.max(left, dt), -1, 7.5) * (F.gone < 1.8 ? 1 : 0), y = yawTo(P.pos, e.pos); F.gone += Math.max(0, v) * dt; if (P.state === 'air') { P.vel.x = Math.sin(y) * v; P.vel.z = Math.cos(y) * v; } else { F.run += v * dt; h.fn = () => F.run; }
  }

  // ------------------------------------------------------------------ stances: the walking guard of the clips is exchanged, so that player.js needs to know nothing
  setStance(s, quiet = false) {
    const { P, C } = this, A = P.anim; if (!this.poses || this.stance === s) return; this.stance = s; this.stanceT = .3; this.turn = 1 - (this.turn ?? 0); const map = new Map([...this.poses.mid, ...this.poses[s]].map(p => [p.n, p])); for (const [n, p] of map) { A.clips.set(n, p.v[this.turn]); A.meta[n] = p.meta; } const t = A.top(); if (t && (t.parts || /^c_/.test(t.name)) && P.armed) t.name += '~'; if (!this.cut) this.combo = 0; if (quiet) return; C.emit('stance', { stance: s, name: STANCES[s].name }); C.emit('cloth', { pos: P.pos.clone() }); if (!P.armed && P.state === 'ground' && !P.busy && !P.drawing) P.draw?.(); this.engage = Math.max(this.engage, 2.5);
  }

  // ------------------------------------------------------------------ choice of the target: the stick decides, without it whoever stands before the sword or comes closest
  heading() { const { P } = this; return P.mag > .3 && P.dir ? Math.atan2(P.dir.x, P.dir.z) : P.camYaw + Math.PI; }
  target(max = 4.6) {
    const { P, C } = this, L = P.lockTarget, free = P.mag <= .3; if (L?.pos && !L.dead && flatDist(L.pos, P.pos) < 6 && Math.abs(L.pos.y - P.pos.y) < 1.8 && (free || Math.abs(wrap(yawTo(P.pos, L.pos) - this.heading())) < 1.2)) return L; const y = this.heading(); let best = null, bs = 1e9;
    for (const e of C.targets(P.pos, max)) { const d = flatDist(e.pos, P.pos), to = yawTo(P.pos, e.pos), cam = Math.abs(wrap(to - y)), a = free ? Math.min(cam, Math.abs(wrap(to - P.yaw)) + .1, e.aware && d < 2.6 ? .9 : 9) : cam; if (e.yielded || Math.abs(e.pos.y - P.pos.y) > 1.6 || a > (d < 1.9 ? 1.7 : 1.05)) continue; const s = d + a * (free ? 1.4 : 2.4) + (e.dummy ? 2.2 : 0) + (e.prop ? 4 : 0); if (s < bs && !(e.prop && d > 2)) { bs = s; best = e; } } return best;
  }
  opportunity() {
    const { P, C } = this; if (P.dead || P.script || P.seat || this.cut?.fixed || P.inWater) return null; const y = this.heading(); let best = null, bd = 9;
    if (this.lockE) return { type: 'lock', target: this.lockE, text: 'Repousser' };
    for (const e of C.enemies) {
      if (e.held || e.yielded || e.far > 22) continue; const d = flatDist(e.pos, P.pos), dy = P.pos.y - e.pos.y, a = Math.abs(wrap(yawTo(P.pos, e.pos) - y)); let type = null;
      if (dy > 2.1 && dy < 15 && d < 5.2 && d > .2 && (a < 1.3 || d < 1.5) && P.state !== 'mantle') { const h = V(P.pos.x, P.pos.y + 1.2, P.pos.z), t = V(e.pos.x, e.pos.y + 1.5, e.pos.z), o = h.clone().add(fwd(yawTo(P.pos, e.pos)).multiplyScalar(Math.min(.8, d))); if (C.col.clear(h, o) && C.col.clear(o, t)) type = 'drop'; }
      else if (Math.abs(dy) < .9 && P.grounded !== false && P.state !== 'air') { if (e.broken > .15 && d < 2.9 && a < 1.2) type = 'execute'; else if (!e.aware && e.alert < .97 && d < 2.5 && a < 1.2 && Math.abs(wrap(yawTo(e.pos, P.pos) - e.yaw)) > 1.75) type = 'assassinate'; }
      if (type && d < bd) { bd = d; best = { type, target: e, text: type === 'execute' ? 'Exécuter' : 'Assassiner' }; } } return best;
  }

  // ------------------------------------------------------------------ which blow
  attack(kind) {
    const { P, C, S } = this, heavy = kind === 'heavy'; if (this.spent && /kick|snow/.test(kind)) return; if (this.guard) this.setGuard(false); if (kind === 'kick') return this.kick(); if (kind === 'snow') return this.throwSnow(); const h = this.hint; if (h && h.type !== 'lock' && !(heavy && h.type !== 'drop')) return h.type === 'drop' ? this.dropOn(h.target) : this.finish(h.target, h.type); if (P.drawing || (this.spent && !(this.counterT > 0) && !(this.riposteT > 0))) return;
    if (P.state === 'air') { if (this.spent) return; this.leapt = true; this.airWait = 9; return this.launch('air', this.target(4.4), .1, { from: .26, air: true }); } this.leapt = false; const e = this.target(heavy ? 5.4 : 4.8);
    if (this.counterT > 0 && this.counterE && !this.counterE.dead && flatDist(this.counterE.pos, P.pos) < 4.2) { this.counterT = 0; P.invT = Math.max(P.invT ?? 0, .22); return this.launch('counter', this.counterE, .06); }
    if (this.riposteT > 0 && this.riposteE && !this.riposteE.dead && flatDist(this.riposteE.pos, P.pos) < 3.6) { const r = this.riposteE; this.riposteT = 0; if (r.health < 46 * S.dmg && r.k.tough < 1.5 && this.duet(r, 'fin1')) return; return this.launch('riposte', r, .06); }
    if (!P.armed) return this.fastDraw(e, heavy); if (this.comboT > .6 && !this.cut) this.combo = 0; const run = P.sprint && P.speed > 4.3;
    if (heavy) { const third = this.combo >= 2; this.combo = 0; if (third) return this.launch('rise', e); if (run) return this.launch('leap', e, .1); if (P.stamina < .1 || !P.anim.has('hv_charge')) return this.launch(P.stamina < .1 ? 'cut1' : 'heavy0', e); return this.charge(e); }
    if ((run || (this.rollT < .45 && P.mag > .3)) && this.combo === 0) { this.combo = 1; return this.launch('run', e, .08); } const id = S.chain[this.combo % S.chain.length]; this.combo = (this.combo + 1) % S.chain.length; this.launch(id, e);
  }
  /** weapon still in the scabbard: the draw is the cut. Standing still, the button may be held: the hand waits on the hilt */
  fastDraw(e, heavy) {
    const { P } = this; this.combo = 1; this.engage = 5; if (!P.anim.has('iai_cut')) return this.oldDraw(e, heavy); if (P.mag > .2 || P.speed > 1.6 || !P.anim.has('iai_idle')) return this.launch('iai', e, .07); const L = this.load = { iai: true, t: 0, key: heavy ? 'heavy' : 'attack', level: 0 };
    L.handle = P.playAction('iai_idle', { fade: .13, loop: true, state: 'attack', move: 0, control: 0, until: Infinity, turn: e ?? null, onEnd: () => { if (this.load === L) this.load = null; if (this.cut === L.cut) this.cut = null; } }); if (!L.handle) this.load = null;
  }
  oldDraw(e, heavy) { const { P } = this, [, ev] = timing(P.anim, 'draw'), at = ev.drawn ?? .4, t0 = Math.max(0, (ev.grab ?? .2) - .1); let out = false; const h = P.playAction('draw', { from: t0, speed: 2.1, fade: .05, state: 'attack', move: 0, dur: at + .02, until: 9, onEvent: n => { if (n === 'drawn' && !out) { out = true; this.unsheathe(); } }, onEnd: c => { this.cut = null; if (!out && !P.dead) { out = true; if (!c) this.unsheathe(); } if (!c) this.launch(heavy ? 'heavy0' : 'cut2', e, .05); } }); if (h) this.cut = { stage: 0, next: 99, fixed: true, handle: h }; }
  unsheathe() { const { P } = this; if (P.armed) return; P.armed = true; P.actor.setWeapon(true); this.blade.reset(); this.C.emit('draw', { fast: true, pos: P.pos.clone() }); this.C.fx.glint(this.blade.tick().at(-1).a, false); }
  /** the heavy cut ripens while the button is down: two levels, each with a short gleam */
  charge(e) { const { P } = this, L = this.load = { t: 0, key: 'heavy', level: 0 }, end = () => { if (this.load === L) this.load = null; }, o = { state: 'attack', move: 0, control: .3, until: Infinity, turn: e ?? null }; L.handle = P.playAction('hv_charge_in', { ...o, fade: .1, speed: 1.25 / this.S.charge, onEnd: c => { if (c || this.load !== L) return end(); L.handle = P.playAction('hv_charge', { ...o, loop: true, fade: .12, onEnd: end }); if (!L.handle) end(); } }); if (!L.handle) this.load = null; this.engage = 5; }
  stepLoad(dt, I) {
    const { P, C, S } = this, L = this.load, k = L.iai ? 1 : 1 / S.charge; L.t += dt * k; this.engage = 5; const e = P.lockTarget?.pos ? P.lockTarget : this.target(5.4), to = P.mag > .3 && !e ? this.heading() : e ? yawTo(P.pos, e.pos) : null; if (L.handle) L.handle.face = null; if (to !== null) P.face?.(to, .14);
    const lv = L.iai ? (L.t > .6 ? 2 : 0) : L.t > 1.15 ? 2 : L.t > .45 ? 1 : 0; if (lv > L.level) { L.level = lv; const b = this.blade.last ?? this.blade.tick().at(-1); C.fx.glint(L.iai ? b.a.clone() : b.b.clone().lerp(b.a, .2), false); C.emit('charge', { level: lv, iai: !!L.iai }); C.shake(.015 * lv); }
    if (I.hit('dodge') || I.hit('block')) { P.cancelAction(); this.load = null; return; } if (I.is(L.key) && L.t < 6) return; if (!L.iai && L.t < .14) return; this.load = null; this.launch(L.iai ? (L.level ? 'iaiFull' : 'iai') : 'heavy' + L.level, e, L.iai ? .05 : .08);
  }
  kick() { const { P } = this; if (P.state === 'air' || P.drawing) return; this.combo = 0; this.launch('kick', this.target(2.6), .07); }
  /** a handful of snow with the edge of the blade: blinds whoever stands close */
  throwSnow() { const { P } = this; if (P.state === 'air' || P.drawing || !P.armed || P.surf?.() !== 'snow') return; this.snowT = 4; this.combo = 0; this.launch('snow', this.target(3.4), .08); }

  // ------------------------------------------------------------------ the blow itself
  launch(id, e = null, fade = .07, o = {}) {
    const { P, C, S } = this, m = MOVES[id], A = P.anim, name = A.has(m.clip) ? m.clip : m.old, tired = !P.useStamina(m.cost * S.cost), [dur, ev] = timing(A, name); let from = Math.min(o.from ?? 0, ev.swing ?? .1); const d = e ? flatDist(e.pos, P.pos) : 0, near = m.body ? .98 : e ? (e.radius ?? .35) + (id === 'thrust' || id === 'cut4' ? 1.0 : .84) : 0, own = rootAt(A, name, dur); this.cut = null; this.load = null;
    const speed = (m.speed ?? 1) * (m.body || m.snow ? 1 : S.speed) * (tired ? .84 : 1), first = ev.hit1_start ?? ev.hit_start ?? .3, sw = ev.swing1 ?? ev.swing ?? .2; if (tired) P.stamina = 0; let move, aim = e ?? this.heading();
    if (o.air) move = 0; else if (m.through && e) { const s1 = Math.min(Math.max(0, d - .7), m.reach), s2 = Math.min(d, .7) + 1.3; aim = yawTo(P.pos, e.pos) + Math.asin(clamp(.72 / Math.max(d, .8), 0, .9)); move = k => s1 * sm(0, first + .02, k * dur) + s2 * sm(first - .03, first + .5, k * dur); } else if (e) { const hit = Math.max(0, sw - .14), top = first + .05; move = homing(P, e, near, m.reach, m.twice ? [[hit, top], [ev.swing - .12, (ev.hit_start ?? .6) + .05]] : [[Math.max(from, hit), top]], dur, from, m.twice ? .95 : .45); } else move = lunge(A, name, Math.min(own, m.reach + .3));
    const cut = { ...m, id, name, stage: 0, hit: new Set(), near: new Map(), tired, fixed: false, next: Math.max((ev.hit_end ?? .4) + .05, (ev.cancel ?? .5) - (m.heavy ? 0 : .05)), target: e, first: !!m.twice && !!ev.hit1_start, lift: name === 'jump_cut' && !o.air, fly: o.air ? { at: first + .04, near, gone: 0, run: 0 } : null }; this.engage = 5; this.comboT = 0; this.blade.tick();
    const h = P.playAction(name, { fade, from, speed, state: 'attack', move, turn: aim, until: ev.cancel, onEvent: n => this.event(cut, n), onEnd: () => { if (cut.draws && !P.armed && P.actor.inHand) this.unsheathe(); if (cut.fly) this.airWait = .8; if (this.cut === cut) { this.cut = null; this.comboT = 0; } } }); if (!h) { if (o.air) this.airWait = .3; return null; } cut.handle = h; this.cut = cut; if (from > 0 && ev.swing && from >= ev.swing - .03) this.event(cut, 'swing'); return cut;
  }
  event(cut, n) {
    const { P, C } = this; if (/^step/.test(n)) return P.footstep?.(n.startsWith('step_r') ? 1 : 0), this.dust(P.pos, 2); if (n === 'grab' && cut.draws) return P.actor.setWeapon(true); if (n === 'drawn' && cut.draws) return this.unsheathe();
    if (n === 'swing' || n === 'swing1') {
      if (cut.draws && !P.armed) this.unsheathe(); if (n === 'swing') { cut.hit = new Set(); cut.near = new Map(); } if (n === 'swing') cut.first = false; cut.stage = 1; cut.closing = false; C.emit('swing', { pos: P.pos.clone(), heavy: !!cut.heavy, n: this.combo, who: P, kick: !!cut.body }); C.emit('cloth', { pos: P.pos.clone() }); C.noise(P.pos, 6); if (cut.body) { for (const e of C.enemies) if (e.far < 2.2) e.reactT = Math.max(e.reactT ?? 0, .3); return; }
      this.trail = true; const K = { mid: [.50, .74, 1], high: [1, .80, .52], low: [.62, .95, .92] }[this.stance]; this.ribbon.set(...K, cut.heavy || cut.strong ? 1.15 : .92); if (cut.snow) return this.flingSnow(); for (const e of C.enemies) if (e.far < 3.8 && Math.abs(wrap(yawTo(P.pos, e.pos) - P.yaw)) < .9) e.react(!!cut.heavy, 0, !!cut.low);
    }
    if (n === 'hit_start' || n === 'hit1_start') { cut.stage = 2; cut.closing = false; if (cut.handle) cut.handle.face = null; } if (n === 'hit_end' || n === 'hit1_end') cut.closing = true; if (n === 'hit1_end' && cut.target && !cut.target.dead && cut.handle) cut.handle.face = cut.target;
    if (n === 'land') { C.emit('land', { pos: P.pos.clone(), surface: P.surf?.() ?? 'snow', impact: .45, who: P }); this.dust(P.pos, 8, .3); C.shake(.05); }
  }
  dust(p, n, s = .15) { if (this.P.surf?.() === 'snow') this.C.fx.snow(p, n, s); }
  flingSnow() { const { P, C } = this, f = fwd(P.yaw), o = P.pos.clone().addScaledVector(f, .7); o.y += .3; for (let i = 0; i < 44; i++) C.fx.add(2, o, C.fx.fan(V(f.x, .42, f.z), .24, 4, 11), rand(.09, .26), rand(.35, .75), [.80, .92, 1.12, .8], { g: 3.5, drag: 2.4 }); C.emit('hit', { pos: o, surface: 'snow', soft: true, heavy: false, target: null }); for (const e of C.enemies) if (e.far < 3.3 && Math.abs(wrap(yawTo(P.pos, e.pos) - P.yaw)) < .65 && Math.abs(e.pos.y - P.pos.y) < 1) if (e.blind()) C.fx.snow(V(e.pos.x, e.pos.y + 1.55, e.pos.z).addScaledVector(f, -.2), 8, .2); }
  /** after the pose of the frame: sweeps the blade */
  sweep(dt) {
    const { P, C, cut } = this; this.noto.update(dt); this.pant(dt); if (cut?.lift && cut.handle) { const y = rootAt(P.anim, cut.name, cut.handle.t, 2) * .75; if (y > .001) { P.actor.root.position.y += y; P.actor.root.updateMatrixWorld(true); } } if (P.state !== 'air') this.leapt = false;
    if (cut?.body) { if (cut.stage === 2) { if (C.strikeKick()) cut.stage = 3; else if (cut.closing) cut.stage = 3; } } if (!P.armed || this.noto.on) { this.blade.reset(); this.trail = false; if (P.armed) this.blade.tick(); return; }
    const s = this.blade.tick(); if (this.trail) this.ribbon.push(s, dt); if (cut?.landAt && cut.handle?.t >= cut.landAt) { cut.landAt = 0; cut.land(); this.trail = true; this.trailT = .08; } if (!cut || !cut.hit) { if (!cut || (this.trailT > 0 && (this.trailT -= dt) <= 0)) this.trail = false; return; } if (cut.body) return;
    if (cut.stage === 2 && !cut.snow) { const n = cut.hit.size; C.strikeWorld(cut, s); if (cut.hit.size > n && [...cut.hit].some(e => !e.obj && !e.blocking)) this.blood = true; const tip = s.at(-1).b, g = this.G.world.height(tip.x, tip.z); if (tip.y < g + .16 && !cut.furrow && P.surf?.() === 'snow') { cut.furrow = true; tip.y = g + .05; C.fx.snow(tip, 7, .16); } } if (cut.stage === 2 && cut.closing) { cut.stage = 3; this.trailT = .06; } if (cut.stage === 3 && (this.trailT -= dt) <= 0) this.trail = false;
  }

  // ------------------------------------------------------------------ kills
  /** a finisher for two: both clips share one frame, the hero at its origin. Returns false when the clips or the place are missing */
  duet(e, want = null) {
    const { P, C } = this, A = P.anim, d = flatDist(e.pos, P.pos), dy = Math.abs(e.pos.y - P.pos.y), low = dy < .95, list = Object.keys(FINS).filter(n => (want ? n === want : n !== 'fin1' && n !== this.lastFin) && A.has(n + '_a') && e.anim.has(n + '_v')); if (!list.length || !low || e.perched) return false; const n = list.sort((a, b) => Math.abs(FINS[a] - d) - Math.abs(FINS[b] - d) + rand(-.5, .5))[0], a = n + '_a', at = A.meta[a]?.pair?.at ?? [0, FINS[n], 180], S = dy > .2 ? this.level(e, at[1]) : null; if (dy >= .35 && !S) return false; const y = S?.yaw ?? yawTo(P.pos, e.pos), f = fwd(y), back = clamp(d - at[1], -.9, 1.3); if (!S && !C.col.clear(V(P.pos.x, P.pos.y + .8, P.pos.z), V(P.pos.x + f.x * (at[1] + .6), P.pos.y + .8, P.pos.z + f.z * (at[1] + .6)))) return false; if (!P.armed) this.unsheathe(); this.lastFin = n;
    const [dur, ev] = timing(A, a), own = glide(A, a), cut = { stage: 0, next: 99, fixed: true, target: e, pairYaw: y, name: a }; let done = false; C.release(e); const O = S ? { x: S.x, z: S.z, yaw: y } : { x: P.pos.x + f.x * back, z: P.pos.z + f.z * back, yaw: y }, go = S && this.sidle(S, own, dur);
    const land = () => { if (done) return; done = true; const p = V(e.pos.x, e.pos.y + (n === 'fin4' ? .4 : 1.15), e.pos.z); C.fx.ink(p, V(-f.z, .3, f.x), true); this.blood = true; C.emit('hit', { pos: p, surface: 'flesh', heavy: true, target: e, kill: true }); C.stop(.11); C.shake(.1); e.die(P.pos); if (!C.enemies.some(x => x.aware)) C.slow(.7, .35); };
    e.play2(n + '_v', O, at, x => { if (x === 'wound') land(); if (x === 'knees' || x === 'fall') C.fx.snow(e.pos, 7, .24); if (x === 'kicked') { C.emit('hit', { pos: e.pos.clone().setY(e.pos.y + 1), surface: 'straw', heavy: true, target: e, kick: true }); C.stop(.05); C.shake(.06); } }, { fade: .12, lift: S?.lift ?? 0, into: S ? .27 : .16 });
    const h = P.playAction(a, { fade: .1, state: 'attack', move: go ?? (k => { const m = own(k), t = k * dur; return [m[0] + back * sm(0, .16, t), m[1]]; }), turn: null, until: ev.cancel, onEvent: x => { if (/^step/.test(x)) { P.footstep?.(x.startsWith('step_r') ? 1 : 0); this.dust(P.pos, 2); } if (/^swing/.test(x)) { this.trail = !(n === 'fin4' && x === 'swing1'); this.trailT = 0; this.ribbon.set(.5, .74, 1, 1.1); C.emit('swing', { pos: P.pos.clone(), heavy: true, n: 0, who: P }); } if (x === 'parry') { const b = this.blade.last; if (b) C.fx.parry(b.b.clone().lerp(b.a, .4), V(-f.x, .6, -f.z)); C.emit('parry', { pos: P.pos.clone().setY(P.pos.y + 1.2), enemy: e }); } if (x === 'hit_end') { land(); this.trailT = .08; } if (x === 'chiburi') this.noto.shake(); if (x === 'cancel') cut.fixed = false; }, onEnd: () => { land(); if (this.cut === cut) this.cut = null; P.invT = Math.min(P.invT, .2); this.trail = false; } });
    if (!h) { e.endPair(); return false; } P.invT = ev.cancel ?? dur; P.yaw = P.moveYaw = P.yaw + wrap(y - P.yaw) * .5; P.face?.(y, .1); cut.handle = h; this.cut = cut; this.engage = 5; return true;
  }
  /** on stairs and slopes: both men circle a little so that they end nearly level with each other. { x, z (hero), yaw, lift (left over, given to the victim) } or null */
  level(e, D) {
    const { P, C } = this, y0 = yawTo(P.pos, e.pos), mx = (P.pos.x + e.pos.x) / 2, mz = (P.pos.z + e.pos.z) / 2, my = (P.pos.y + e.pos.y) / 2, foot = (x, z) => C.col.ground(x, my, z, .8, 1)?.point.y; let best = null, bs = 9;
    for (const a of [0, .35, -.35, .65, -.65, .95, -.95, 1.25, -1.25]) { const f = fwd(y0 + a), x = mx - f.x * D / 2, z = mz - f.z * D / 2, u = mx + f.x * D / 2, w = mz + f.z * D / 2, h = foot(x, z), v = foot(u, w); if (h === undefined || v === undefined || Math.abs(h - v) > .42) continue; const s = Math.abs(h - v) + Math.abs(a) * .16; if (s >= bs || !C.col.clear(V(x, h + 1, z), V(u + f.x * .35, v + 1, w + f.z * .35)) || !C.col.clear(V(P.pos.x, P.pos.y + 1, P.pos.z), V(x, h + 1, z)) || !C.col.clear(V(e.pos.x, e.pos.y + 1, e.pos.z), V(u, v + 1, w))) continue; bs = s; best = { x, z, yaw: y0 + a, lift: clamp((h - v) * .75, -.3, .3) }; }
    return best;
  }
  /** the hero's own way to that place, in whatever direction he looks meanwhile */
  sidle(S, own, dur) { const { P } = this, wx = S.x - P.pos.x, wz = S.z - P.pos.z, F = fwd(S.yaw), s = [0, 0]; let k0 = 0, m0 = own(0); return k => { if (k <= k0) return [s[0], s[1]]; const m = own(k), g = sm(0, .27, k * dur) - sm(0, .27, k0 * dur), a = m[0] - m0[0], b = m[1] - m0[1], x = wx * g + F.x * a - F.z * b, z = wz * g + F.z * a + F.x * b, f = fwd(P.yaw); s[0] += x * f.x + z * f.z; s[1] += -x * f.z + z * f.x; k0 = k; m0 = m; return [s[0], s[1]]; }; }
  /** the turn of the body drawn into a clip */
  turnRoot() { const { P, cut } = this; if (cut?.pairYaw === undefined || !cut.handle || cut.handle.done) return; const r = rootAt(P.anim, cut.name, cut.handle.t, 3) * Math.PI / 180; if (Math.abs(r) > .01) P.yaw = P.moveYaw = cut.pairYaw + r; }
  finish(e, type) {
    const { P, C } = this; if (type === 'execute' && !(e.k.tough > 1.5 && e.health > e.maxHealth * .4) && this.duet(e)) return; if (!P.armed) this.unsheathe(); const d = flatDist(e.pos, P.pos), [, ev] = timing(P.anim, 'finisher'), chief = e.k.tough > 1.5 && type === 'execute' && e.health > e.maxHealth * .4; e.stopBlow(); e.held = true; e.act = null; e.setBlock(false); C.release(e); if (type === 'assassinate') e.anim.play('idle', { fade: .2, loop: true }); this.engage = 4; const cut = { stage: 0, next: 99, fixed: true, target: e }; let done = false;
    const land = () => { if (done) return; done = true; e.held = false; const s = this.blade.last, p = V(e.pos.x, e.pos.y + 1.15, e.pos.z), dir = fwd(P.yaw); this.trail = false; C.fx.ink(p, V(-dir.z, .35, dir.x), true); C.emit('hit', { pos: p, surface: 'flesh', heavy: true, target: e, kill: !chief, silent: type === 'assassinate' }); C.stop(.09); C.shake(.09); if (chief) { e.broken = 0; e.posture = 0; e.hit({ dmg: e.maxHealth * .36, from: P.pos, heavy: true, sure: true }); } else { e.silent = type === 'assassinate'; e.die(P.pos); e.push.copy(dir).multiplyScalar(1.4); } if (type === 'assassinate') P.heal?.(6); };
    const h = P.playAction('finisher', { fade: .08, from: .1, speed: 1.05, state: 'attack', move: k => lungeIn(P, d - .92, k), turn: e, until: ev.cancel - .35, onEvent: n => { if (n === 'swing') { this.trail = true; this.ribbon.set(.5, .74, 1, 1.1); C.emit('swing', { pos: P.pos.clone(), heavy: true, n: 0, who: P }); } if (n === 'hit_start') { h.face = null; cut.landAt = ev.hit_start + (ev.hit_end - ev.hit_start) * .55; } if (n === 'cancel') cut.fixed = false; }, onEnd: () => { e.held = false; if (this.cut === cut) this.cut = null; P.invT = 0; } }); if (!h) { e.held = false; return; } P.invT = 1.5; cut.handle = h; cut.land = land; this.cut = cut;
  }
  /** from a roof: a leap with the sword overhead, the landing is the cut */
  dropOn(e) {
    const { P, C } = this; if (!P.startScript) return; P.cancelAction?.(); if (P.state === 'hang' || P.state === 'climb') P.setState('air'); if (!P.armed) this.unsheathe(); const p0 = P.pos.clone(), h = p0.y - e.pos.y, dur = clamp(.3 + Math.sqrt(2 * h / 21), .55, 1.35), [, ev] = timing(P.anim, 'heavy'), to = V(), cut = { stage: 0, next: 99, fixed: true, target: e }; this.cut = cut; P.invT = dur + 1; let rush = 0; C.emit('jump', { pos: p0 });
    const spot = () => { const y = flatDist(p0, e.pos) > .3 ? yawTo(p0, e.pos) : P.yaw; return to.set(e.pos.x - Math.sin(y) * .85, e.pos.y, e.pos.z - Math.cos(y) * .85); };
    P.startScript(dur, (k, p) => { spot(); if (k > .75) { e.held = true; } p.x = p0.x + (to.x - p0.x) * k; p.z = p0.z + (to.z - p0.z) * k; const a = .55; p.y = p0.y + (to.y - p0.y) * (k * k * 1.0) + a * 4 * k * (1 - k) * .5; if (k > .8 && !rush) { rush = 1; this.trail = true; this.ribbon.set(.5, .74, 1, 1.2); } }, () => {
      const g = C.col.ground(to.x, to.y, to.z, 1.2, 2); P.pos.set(to.x, g?.point.y ?? to.y, to.z); P.peak = P.pos.y; P.vel.set(0, 0, 0); P.setState('ground'); C.emit('land', { pos: P.pos.clone(), surface: P.surf?.() ?? 'snow', impact: .8 }); C.emit('swing', { pos: P.pos.clone(), heavy: true, n: 0, who: P }); C.shake(.2); C.fx.snow(P.pos, 14, .4); e.held = false;
      const pt = V(e.pos.x, e.pos.y + 1.2, e.pos.z), dir = fwd(P.yaw), chief = e.k.tough > 1.5 && e.health > e.maxHealth * .55; let done = false; const land = () => { if (done) return; done = true; C.fx.ink(pt, V(dir.x * .3, -1, dir.z * .3), true); C.emit('hit', { pos: pt, surface: 'flesh', heavy: true, target: e, kill: !chief }); C.stop(.11); C.slow(.45, .4); if (chief) { e.hit({ dmg: e.maxHealth * .5, from: P.pos, heavy: true, sure: true }); e.crack(); } else { e.die(P.pos); e.push.copy(dir).multiplyScalar(1); } };
      const h = P.playAction('heavy', { from: Math.max(0, ev.hit_start - .05), fade: .05, state: 'attack', move: 0, until: ev.cancel, onEvent: n => { if (n === 'hit_start') land(); if (n === 'cancel') cut.fixed = false; }, onEnd: () => { land(); if (this.cut === cut) this.cut = null; this.trail = false; } }); if (!h) { land(); this.cut = null; } else cut.handle = h; }, { yaw: yawTo(p0, e.pos), clip: 'heavy', from: .1, speed: Math.max(.1, (ev.swing - .13) / dur), fade: .16, state: 'air' }); this.engage = 5;
  }

  // ------------------------------------------------------------------ steps out of the way
  /** in front of an opponent a dodge to the side is a short step that keeps the sword on him ; twice in a row it is a roll */
  dodge(roll) {
    const { P, C } = this, L = P.lockTarget, again = this.dodgeT < .55; this.dodgeT = 0; this.drop0(); C.emit('dodge', { pos: P.pos.clone() }); if (P.armed && L?.pos && !again && P.mag > .2 && P.anim.has('side_l') && P.state !== 'air') {
      const a = wrap(this.heading() - yawTo(P.pos, L.pos)); if (Math.abs(a) > .8) { const back = Math.abs(a) > 2.35, n = back ? 'dodge_b' : a > 0 ? 'side_l' : 'side_r', own = glide(P.anim, n, 1, 1.12), d = flatDist(L.pos, P.pos); if (P.playAction(n, { state: 'roll', fade: .05, speed: back ? 1.15 : 1.12, turn: L, move: back ? -2.4 : k => [clamp(d - 1.7, -.2, .5) * sm(0, .6, k), own(k)[1]], until: back ? undefined : timing(P.anim, n)[1].cancel })) { P.useStamina(.12); P.invT = .34; C.emit('cloth', { pos: P.pos.clone() }); this.dust(P.pos, 4, .2); return true; } } }
    return roll();
  }
  drop0() { this.load = null; if (this.guard) this.setGuard(false); }
  /** a blade goes through the place he has just left */
  evaded(e) { const { P, C } = this; if (this.dodgeT > .30 || this.counterT > 0 || !e || e.dead || this.cut) return; this.counterT = 1; this.counterE = e; P.stamina = Math.min(1, P.stamina + .15); C.slow(.5, .36); C.fx.glint(V(P.pos.x, P.pos.y + 1.3, P.pos.z), false); C.emit('dodge', { pos: P.pos.clone(), perfect: true }); e.cd = Math.max(e.cd, .8); }

  // ------------------------------------------------------------------ guard
  setGuard(v) { const { P } = this; if (this.guard === v) return; this.guard = v; const A = P.anim; if (v) { this.guardT = this.guardOff > .22 ? 0 : 9; if (P.state === 'ground') P.setState('block'); } else { this.guardOff = 0; if (A.upper === 'block') A.stopUpper(.14); if (P.state === 'block' && !P.busy) P.setState('ground'); } }
  doGuard(I, dt) {
    const { P, C } = this; this.guardT += dt; this.guardOff += dt; const want = I.is('block') && !this.load && !P.script && !P.seat && !P.roll && !P.dead && ['ground', 'block', 'attack', 'hurt'].includes(P.state); if (!want) { if (this.guard) this.setGuard(false); return; } if (!P.armed) { if (!P.drawing && !P.busy) P.draw?.(); return; } if (P.drawing) return;
    if (this.cut) { if (this.cut.fixed || ((this.cut.stage > 0 || !I.hit('block')) && !(P.action?.t >= this.cut.next))) return; P.cancelAction?.(); } if (P.busy && P.actionState !== 'block') return; if (!this.guard) this.setGuard(true); this.engage = Math.max(this.engage, 2.5); if (P.state === 'ground') P.setState('block');
    if (!P.busy && !P.up && P.anim.upper !== 'block') P.anim.play('block', { layer: 'upper', fade: .07, loop: true }); const v = Math.hypot(P.vel.x, P.vel.z); if (v > 1.9 && !P.busy) P.vel.multiplyScalar(1.9 / v); const e = P.lockTarget ?? this.threat() ?? C.nearest(P.pos, 5, true); if (e && !P.busy) P.face?.(yawTo(P.pos, e.pos), .1); P.stamina = Math.max(0, P.stamina - dt * (P.staminaT <= 0 ? .3 : .03));   // behind a raised guard one hardly gets his breath back
  }
  /** whoever is about to strike: the guard turns to him by itself */
  threat() { let b = null, bd = 4.4; for (const e of this.C.enemies) if (e.act?.strike && e.far < bd) { bd = e.far; b = e; } return b; }
  strain(x) { this.posture = Math.min(1, this.posture + x); this.postT = 1.1; }
  /** an enemy blade arrives. Returns 'parry' | 'block' | 'break' | null */
  guardAgainst(e, h, point, way = null) {
    const { P, C, S } = this; if (!this.guard || Math.abs(wrap(yawTo(P.pos, e.pos) - P.yaw)) > 1.35) return null; const dir = fwd(P.yaw), A = P.anim; if (h.fierce) { this.setGuard(false); return null; } const win = S.parry * C.level.window;
    if (this.guardT <= win) {
      const full = this.perfect = this.guardT <= win * .55, side = way ? way.x * dir.z - way.z * dir.x : 0, n = pick(A, way && way.y < -.72 ? 'deflect_h' : side > 0 ? 'deflect_l' : 'deflect_r', 'parry'); if (!h.arrow && !full && this.canLock(e) && h.heavy && Math.random() < .4) { this.startLock(e); return 'parry'; }
      P.playAction(n, { state: 'block', fade: .03, move: 0, until: .12, speed: 1.1 }); C.fx.parry(point, dir.clone().multiplyScalar(-.3).add(V(0, .6, 0)), full); C.emit('parry', { pos: point.clone(), enemy: e, perfect: full }); C.stop(full ? .11 : .06); C.shake(full ? .08 : .05); if (full) { C.slow(.55, .28); this.riposteT = 1.15; this.riposteE = e; } P.stamina = Math.min(1, P.stamina + (full ? .2 : .08)); this.posture = Math.max(0, this.posture - .25); if (!h.arrow) e.parried(full); this.guardT = 0; e.stopped = 0; return 'parry'; }
    const cost = h.heavy ? .24 : h.arrow ? .08 : .14, had = P.stamina >= cost * .6; P.useStamina?.(cost); this.strain(h.heavy ? .34 : h.arrow ? .1 : h.low ? .28 : .19); e.stopped = (e.stopped ?? 0) + 1; C.fx.sparks(point, dir.clone().multiplyScalar(-1).add(V(0, .5, 0)), h.heavy ? 20 : 13, .9); C.emit('block', { pos: point.clone(), who: P, heavy: h.heavy }); C.stop(.05); C.shake(h.heavy ? .12 : .07); P.push?.addScaledVector(dir, h.heavy ? -3.2 : -2.1); if (!had || this.posture >= 1) { if (!had) P.stamina = 0; this.posture = .35; this.setGuard(false); return 'break'; } P.playAction('block_hit', { state: 'block', fade: .04, move: 0, until: .16 }); return 'block';
  }
  /** wounded: the body goes with the blow, whatever was being prepared is lost */
  struck(dir, hot) { const { P } = this; this.load = null; this.cut = null; this.trail = false; this.combo = 0; this.riposteT = this.counterT = 0; this.airWait = Math.min(this.airWait, .8); this.strain(hot.heavy ? .2 : .1); if (P.dead || P.state === 'air' || P.climbing || P.inWater) return; const f = fwd(P.yaw), l = dir.x * f.z - dir.z * f.x, n = l > 0 ? 'rx_r' : 'rx_l'; if (Math.abs(l) > .5 && !hot.heavy && P.anim.has(n)) P.playAction(n, { state: 'hurt', fade: .05, until: .28 }); }

  // ------------------------------------------------------------------ blade lock: guard against guard, the one who pushes wins
  canLock(e) { return this.lockWait <= 0 && !this.lockE && ['sword', 'chief'].includes(e.role) && !e.perched && e.anim.has('lock_v') && this.P.anim.has('lock_a') && this.C.enemies.filter(x => x.aware && x.far < 6).length <= 2; }
  /** a strong cut stopped by a guard */
  clash(e, cut) { if (cut.heavy && this.canLock(e) && Math.random() < .5) this.startLock(e); }
  startLock(e) {
    const { P, C } = this, y = yawTo(P.pos, e.pos), at = P.anim.meta.lock_a?.pair?.at ?? [0, 1.27, 180]; this.setGuard(false); this.cut = null; this.lockWait = 16; this.lockT = 3.4; this.push = .46; const h = P.playAction('lock_a', { loop: true, fade: .1, state: 'attack', move: 0, control: 0, until: Infinity, turn: y, onEnd: () => { if (this.lockE === e) this.endLock(); } }); if (!h) { this.lockT = 0; return; } this.lockE = e; this.lockH = h; e.play2('lock_v', { x: P.pos.x, z: P.pos.z, yaw: y }, at, null, { loop: true }); C.fx.sparks(V(P.pos.x, P.pos.y + 1.35, P.pos.z).addScaledVector(fwd(y), .62), V(0, 1, 0), 14, .7); C.emit('block', { pos: P.pos.clone(), who: P, heavy: true }); C.emit('lockblades', { on: true, enemy: e }); C.stop(.06); C.shake(.08);
  }
  stepLock(dt, I) {
    const { P, C } = this, e = this.lockE; this.engage = 5; this.buf = null; P.fighting = true; if (e.dead || P.dead) return this.endLock(); this.hint = { type: 'lock', target: e, text: 'Repousser' }; this.lockT -= dt; this.push -= dt * (.26 + .08 * e.k.tough) * (C.level.hurt > 1 ? 1.2 : 1); if (I.hit('attack') || I.hit('heavy')) { this.push += .135; C.shake(.02); this.dust(P.pos, 1); } if (Math.random() < dt * 5) C.fx.sparks(V(P.pos.x, P.pos.y + rand(1.25, 1.45), P.pos.z).addScaledVector(fwd(P.yaw), .62), V(rand(-1, 1), 1, 0), 3, .5);
    if (this.push < 1 && this.push > 0 && this.lockT > 0) return; const won = this.push >= .5, y = P.yaw, o = { x: P.pos.x, z: P.pos.z, yaw: y }; this.endLock(); this.hint = null; C.emit('parry', { pos: P.pos.clone().setY(P.pos.y + 1.3), enemy: e }); C.stop(.07); C.shake(.12);
    if (won) { P.playAction(pick(P.anim, 'lock_win', 'parry'), { state: 'attack', fade: .06, turn: y, until: .3 }); e.unguard(1.35); e.push.addScaledVector(fwd(y), 4); e.posture = Math.min(.95, e.posture + .3 / e.k.tough); this.riposteT = 1.2; this.riposteE = e; } else { P.playAction(pick(P.anim, 'lock_lose', 'block_hit'), { state: 'hurt', fade: .06, turn: y, until: .5 }); this.strain(.35); P.useStamina(.2); e.do(pick(e.anim, 'lock_win', 'e_attack1'), { fade: .06 }); e.cd = .9; }
  }
  endLock() { const e = this.lockE; this.lockE = null; this.lockT = 0; if (e?.pair && !e.dead) e.endPair(); const h = this.lockH; this.lockH = null; if (h && !h.done) h.cancel(); this.C.emit('lockblades', { on: false }); }

  // ------------------------------------------------------------------ lock-on
  toggleLock() { const { P, C } = this; if (P.lockTarget) { P.lockTarget = null; return; } P.lockTarget = this.seek(P.camYaw + Math.PI, 18); }
  seek(yaw, max, not = null, side = 0) { const { P, C } = this; let best = null, bs = 1e9; for (const e of C.targets(P.pos, max)) { if (e === not || e.prop || e.yielded || Math.abs(e.pos.y - P.pos.y) > 7) continue; const a = wrap(yawTo(P.pos, e.pos) - yaw), d = flatDist(e.pos, P.pos); if (side ? a * side >= 0 || Math.abs(a) > 2 : Math.abs(a) > 1.1) continue; const s = Math.abs(a) * 7 + d * .5 + (e.dummy ? 8 : 0) + (e.aware ? 0 : 1.5); if (s < bs && C.col.clear(V(P.pos.x, P.pos.y + 1.5, P.pos.z), V(e.pos.x, e.pos.y + 1.4, e.pos.z))) { bs = s; best = e; } } return best; }
  lock(dt) { const { P, C, G } = this, L = P.lockTarget; this.flick = (this.flick + (G.input.mx || 0)) * Math.exp(-9 * dt); if (!L) return; if (L.dead || L.yielded) { P.lockTarget = C.active ? this.seek(P.camYaw + Math.PI, 10, L) ?? C.nearest(P.pos, 9, true) : null; return; } const d = L.pos.distanceTo(P.pos); if (d > 24 || P.climbing || P.inWater) { P.lockTarget = null; return; } if (Math.abs(this.flick) > 210) { const n = this.seek(yawTo(P.pos, L.pos), 14, L, Math.sign(this.flick)); this.flick = 0; if (n) P.lockTarget = n; } }
}
/** root motion of the finisher scaled to the distance of the victim, in the rhythm of the clip */
function lungeIn(P, metres, k) { return lunge(P.anim, 'finisher', clamp(metres, -.3, 2.4))(k); }
