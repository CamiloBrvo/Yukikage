// The fight: owns the bandits (enemy.js, brain.js, kinds.js, gear.js), the player's sword (hero.js, moves.js, noto.js), arrows (arrows.js) and effects (fx.js), and settles who touches whom.
//
// WHAT OTHER SYSTEMS MAY USE (G.combat = C)
//  C.active            a fight is going on (event combat{on} when it changes)
//  C.enemies           living bandits: { pos (feet), yaw, health, maxHealth, posture 0..1 (1 = broken, open to an execution), broken (seconds left), alert 0..1 (1 = has seen the player), aware, state, name, kind (body), role, far (metres), height, yielded }
//  C.all               the same with the dead ones ({ dead: true })
//  C.hint              what the attack button would do right now, or null: { type 'assassinate' | 'execute' | 'drop' | 'lock', target, text }. Also sent as prompt{ text, key: 'attack', source: 'combat' }, then prompt null
//  C.blocking          the player holds his guard          C.dummies  [{ pos, wobble }]          C.stance 'mid' | 'high' | 'low'          C.heroPosture 0..1 (1 = his guard gives way)          C.spent  out of breath: he cannot strike before a quarter of the bar is back (event tired{on})
//  C.spawn(spec)       -> Promise<Enemy>: one more fighter { kind: 'bandit_a', role: 'spear', x, z, r?, group? } ; C.remove(enemy) takes him away. For a training hall: enemy.spot(true) starts the fight, enemy.reset() puts him back
//  C.reset()           everybody alive again at home (new game)          C.noise(pos, metres) bandits hear it          C.level  the numbers of G.settings.difficulty ('calme' | 'normal' | 'rude')
//  C.wake()            leaves the 'dead' state at once (the interface does it through P.respawn(); otherwise after 14 s)       C.safe = { pos, yaw } where the player wakes up: the last lamp he lit, else the spawn
//  settings            G.settings.difficulty, G.settings.autoSheathe (true: the hero puts his sword away by himself after a fight)
//  extra events        telegraph{pos,heavy,red,arrow,enemy} (a blow is coming ; red: cannot be parried), enemy.broken | open | call | taunt | rage | fear | surrender {enemy} ; hit / block / swing / draw / sheathe carry `who` for the bandits ; hit.kill, hit.silent, enemy.death.silent
//                      stance{stance,name}  parry{perfect}  dodge{perfect}  charge{level}  lockblades{on}  noto{phase: 'chiburi' | 'insert' | 'click', pos}  tip{text, key, time} (one quiet line, drawn by hud.js)
import * as THREE from 'three';
import { Enemy } from './enemy.js';
import { Hero } from './hero.js';
import { FX } from './fx.js';
import { Arrows } from './arrows.js';
import { cast } from './kinds.js';
import { levelOf } from './moves.js';
import { gameMaterial } from '../render/materials.js';
import { wallSurface } from '../player/parkour.js';
import { V, clamp, lerp, wrap, flatDist, yawTo, fwd, axisDistance, rand, sm } from './util.js';
const PROPS = { dummy_a: [.34, 1.75, 'straw'], barrel_a: [.42, .95, 'wood'], crate_a: [.5, .82, 'wood'] }, REVIVE = 1500, BODY = .22, pt = V(), best = V(), axis = V(), mt = new THREE.Matrix4(), mq = new THREE.Quaternion();

class Combat {
  constructor(G) { this.G = G; this.P = G.player; this.col = G.world.col; this.time = 0; this.dt = 0; this.fx = new FX(G); this.enemies = []; this.all = []; this.active = false; this.calm = 9; this.tokens = new Set(); this.grantT = -9; this.stopT = 0; this.slowT = 0; this.slowK = 1; this.props = []; this.lit = []; this.litT = 0; this.shown = null; this.deathT = -1; this.safe = null; this.blocking = false; this.hint = null; this.arrows = new Arrows(this); this.shotT = -9; this.archer = null; G.settings.difficulty ??= 'normal'; G.settings.autoSheathe ??= true; }
  get level() { return levelOf(this.G.settings); }
  /** 0 in a duel, .7 against two, 1.1 against three, 1.6 against four, 2.1 beyond (archers and men who gave up do not count) */
  get press() { const n = this.enemies.filter(x => x.aware && !x.dead && !x.yielded && !x.cowed && x.far < 12 && x.role !== 'bow').length; return n < 2 ? 0 : n < 3 ? .7 : n < 4 ? 1.1 : n < 5 ? 1.6 : 2.1; }
  /** the wits of one man: whole in a duel, less in a pack */
  get wits() { const L = this.level; return L.wits * lerp(1, L.pack, Math.min(1, this.press)); }
  get stance() { return this.hero?.stance ?? 'mid'; }
  get spent() { return !!this.hero?.spent; }
  get heroPosture() { return this.hero?.posture ?? 0; }
  async init() {
    const G = this.G, W = G.world; for (const o of W.objects) { const p = PROPS[o.name]; if (!p) continue; const pool = W.pools.find(q => q.name === o.name); this.props.push({ obj: o, pos: o.pos, radius: p[0] * o.s, height: p[1] * o.s, surface: p[2], dummy: o.name === 'dummy_a', prop: o.name !== 'dummy_a', wobble: 0, wv: 0, ax: V(1, 0, 0), pool, eye: 1.4 }); } this.dummies = this.props.filter(p => p.dummy);
    if (this.P?.actor) this.hero = await new Hero(this).init(); else console.warn('[combat] no player');
    await this.arrows.init(); this.all = await Promise.all(cast(W.layout.enemies ?? []).map((s, i) => new Enemy(this, s, i).init())); this.enemies = this.all.slice(); this.nextId = this.all.length; this.clock(true);
    const E = G.events; E.on('step', d => { if (d.who === this.P) this.noise(d.pos, d.speed > 5 ? 10 : d.speed > 2.6 ? 3.6 : 1.4); }); E.on('land', d => this.noise(d.pos, 3 + 9 * (d.impact ?? .3))); E.on('roll', d => this.noise(d.pos, 5)); E.on('bell', d => this.noise(d.pos, 40));
    E.on('lamp', ({ lamp, on }) => { const P = this.P; if (on && P && G.state === 'play' && lamp.pos.distanceTo(P.pos) < 3.2 && P.grounded) this.safe = { pos: P.pos.clone(), yaw: P.yaw }; }); E.on('death', () => { this.deathT = 0; this.slow(.35, .9); this.tokens.clear(); }); E.on('respawn', () => this.back());
    E.on('state', ({ to }) => { if (to !== 'play') { this.stopT = this.slowT = 0; G.timeScale = 1; } if (to === 'dead' && !G.manual) { clearTimeout(this.timer); this.timer = setTimeout(() => this.wake(), 14000); } }); return this;
  }
  async spawn(spec) { const e = await new Enemy(this, cast([{ kind: 'bandit_a', ...spec }])[0], this.nextId++).init(); e.guest = true; this.all.push(e); this.enemies.push(e); return e; }
  remove(e) { this.release(e); this.releaseShot(e); this.all = this.all.filter(x => x !== e); this.enemies = this.enemies.filter(x => x !== e); if (this.P.lockTarget === e) this.P.lockTarget = null; e.dropped?.node.removeFromParent(); e.gear.arrow?.removeFromParent(); e.mound?.removeFromParent(); if (e.ribbon) { e.ribbon.mesh.removeFromParent(); e.ribbon.g.dispose(); this.fx.ribbons = this.fx.ribbons.filter(r => r !== e.ribbon); } e.actor.dispose(); }
  /** bandits of the night: { hours: [22, 4] } */
  clock(now = false) { const h = this.G.sky?.hours ?? 12; for (const e of this.all) { const H = e.spec.hours; if (!H || e.dead) continue; const on = H[0] < H[1] ? h >= H[0] && h < H[1] : h >= H[0] || h < H[1]; if (on === !e.away || (!now && e.far < 45) || e.aware) continue; e.away = !on; e.actor.show(on); if (on) { e.reset(); this.enemies.push(e); } else this.enemies = this.enemies.filter(x => x !== e); } }
  emit(n, d) { this.G.events.emit(n, d); }

  // ------------------------------------------------------------------ frame
  update(dt) {
    const G = this.G, P = this.P; this.time += dt; this.dt = dt; this.timeWarp(G.dt || dt); if (!P) return;
    this.hero?.update(dt); this.hero?.sweep(dt); for (const e of this.all) { if (e.away) continue; e.restore?.(); e.update(dt); if (!e.dead && !e.sleeping) e.attackFrame(dt); } this.arrows.update(dt);
    this.bodies(); this.wobble(dt); this.revive(dt); this.fx.update(dt); this.blocking = !!this.hero?.guard; this.hint = this.hero?.hint ?? null; this.prompt();
    const on = !P.dead && this.enemies.some(e => e.aware && e.far < 30); this.calm = on ? 0 : this.calm + dt; const act = on || (this.active && this.calm < 2.6 && !P.dead); if (act !== this.active) { this.active = act; this.emit('combat', { on: act }); }
    if (this.deathT >= 0) { this.deathT += dt; if (P.dead) P.deadT = Math.min(P.deadT ?? 0, 5); if (this.deathT > 2.3) { this.deathT = -1; G.setState('dead'); } }
  }
  /** hit stop and slow motion, measured in real seconds */
  timeWarp(real) { this.stopT -= real; this.slowT -= real; this.G.timeScale = this.stopT > 0 ? .035 : this.slowT > 0 ? this.slowK : 1; }
  stop(s) { this.stopT = Math.max(this.stopT, s); } slow(s, k) { if (this.slowT > s) return; this.slowT = s; this.slowK = k; } shake(a) { this.P?.camera?.shake?.(a); }
  ribbonFor() { return this.fx.ribbon(); }
  prompt() { const h = this.hint, k = h ? h.type + (h.target?.i ?? '') : null; if (k === this.shown) return; this.shown = k; this.emit('prompt', h ? { text: h.text, key: 'attack', source: 'combat' } : null); }
  /** back to the last safe place; the bandits go home and heal, the dead stay dead */
  wake() { const P = this.P; if (!P?.dead && this.G.state !== 'dead') return; P.respawn(); }
  /** after any respawn, ours or the one asked for in the interface */
  back() {
    const G = this.G, P = this.P, s = this.safe; clearTimeout(this.timer); this.deathT = -1; if (s) P.teleport(s.pos.x, s.pos.y, s.pos.z, s.yaw); for (const e of this.enemies) { e.act = null; e.held = false; e.setBlock(false); e.reset(); } this.calls = []; this.tokens.clear();
    if (this.active) { this.active = false; this.emit('combat', { on: false }); } G.sky?.skip?.(4, .5); if (G.state === 'dead') G.setState('play');
  }
  reset() { this.tokens.clear(); this.archer = null; this.arrows.clear(); this.hero?.drop(); if (this.hero) { this.hero.posture = 0; this.hero.setStance('mid', true); } this.calls = []; this.grantT = -9; for (const e of this.all) e.reset(); this.enemies = this.all.filter(e => !e.away); this.safe = null; }

  // ------------------------------------------------------------------ who touches whom
  targets(p, max) { const out = []; for (const e of this.enemies) if (e.pos.distanceTo(p) < max + 1) out.push(e); for (const d of this.props) if (Math.abs(d.pos.x - p.x) < max && Math.abs(d.pos.z - p.z) < max) out.push(d); return out; }
  nearest(p, max, aware = false) { let b = null, bd = max; for (const e of this.enemies) { if (aware && !e.aware) continue; const d = e.pos.distanceTo(p); if (d < bd) { bd = d; b = e; } } return b; }
  /** where the edge meets a body: the point, or null as long as it has not arrived. The blow counts when the steel is in the flesh (tight), or at its closest when it only grazes (wide). near: Map kept for the length of the blow ; last: the open part of the cut is over */
  touch(segs, t, wide, tight, near, last = false) {
    let d0 = 9; for (const s of segs) { const d = axisDistance(s, t.pos, .15, (t.height ?? 1.7) - .1, pt); if (d < d0) { d0 = d; best.copy(pt); } } const old = near.get(t); if (d0 < wide && (!old || d0 < old.d)) near.set(t, { d: d0, p: best.clone() }); const m = near.get(t); return m && (d0 <= tight || last || d0 > m.d + .06) ? m.p : null;
  }
  /** the player's blade during the open part of a cut */
  strikeWorld(cut, segs) {
    const P = this.P, H = this.hero, S = H.S, dir = bladeDir(segs, P.yaw), f = fwd(P.yaw), flat = V(dir.x, 0, dir.z).multiplyScalar(.5).add(f), dmg = cut.dmg * S.dmg * (cut.tired ? .6 : 1) * (cut.first ? cut.twice : 1) * rand(.93, 1.07), power = (cut.heavy ? 1.25 : cut.strong ? 1 : .8) * (S === H.stances.high ? 1.15 : 1);
    for (const t of this.targets(P.pos, 3.4)) {
      if (cut.hit.has(t) || t.dead) continue; const R = t.radius ?? .32, wide = R + (t.prop ? .02 : .14), p = this.touch(segs, t, wide, t.prop || t.blocking ? wide : Math.min(BODY, wide - .04), cut.near, cut.closing); if (!p) continue; cut.hit.add(t); if (Math.abs(wrap(yawTo(P.pos, t.pos) - P.yaw)) > (cut.through ? 2.4 : 1.7)) continue; const heavy = !!(cut.heavy || cut.strong);
      if (t.obj) { this.knock(t, flat, heavy); if (t.dummy) { this.fx.straw(p, flat.clone().multiplyScalar(.6), heavy ? 22 : 14); this.shake(heavy ? .08 : .045); this.stop(.055 * power); } else { this.fx.chips(p, V().copy(flat).negate(), 9); this.stop(.04); this.shake(.04); } this.emit('hit', { pos: p, surface: t.surface, heavy, target: t }); continue; }
      const c = V(t.pos.x, clamp(p.y, t.pos.y + .85, t.pos.y + 1.32), t.pos.z).lerp(p, .45), r = t.hit({ dmg, from: P.pos, heavy: !!cut.heavy, strong: !!cut.strong, point: c, dir, post: cut.post * S.post, opens: !!cut.opens, low: !!cut.low, stance: H.stance });
      if (r === 'block' || r === 'open') { this.fx.slide(p, segs, V().copy(f).negate().add(V(0, .4, 0)), heavy ? 22 : 15); this.emit('block', { pos: p, who: t, heavy }); this.emit('hit', { pos: p, surface: 'metal', heavy, target: t }); this.stop(r === 'open' ? .09 : .05); this.shake(r === 'open' ? .1 : .06); if (r === 'block') { P.push?.addScaledVector(f, -1.6); H.clash(t, cut); if (cut.handle && !heavy) cut.next += .2; } }
      else if (r) { this.fx.ink(c, dir, heavy); this.emit('hit', { pos: c, surface: 'flesh', heavy, target: t, kill: t.dead }); this.stop((t.dead ? .1 : .065) * power); this.shake((heavy ? .1 : .06) * (t.dead ? 1.2 : 1)); if (t.dead && !this.enemies.some(e => e.aware)) this.slow(.6, .35); }
    }
    if (!cut.wall && !cut.hit.size) { const s = segs.at(-1), d = V().subVectors(s.b, s.a), l = d.length(); d.divideScalar(l); const h = this.col.raycast(s.a, d, l * .93, { terrain: false, filter: it => !PROPS[it.kind] }); if (h) { cut.wall = true; const stone = wallSurface(h.item) === 'stone'; if (stone) this.fx.sparks(h.point, h.normal, 9, .7); else this.fx.chips(h.point, h.normal, 6); this.emit('hit', { pos: h.point.clone(), surface: stone ? 'metal' : 'wood', heavy: false, target: null }); this.shake(.035); } }
  }
  /** a kick of the hero: who stands in front of him */
  strikeKick() {
    const P = this.P, f = fwd(P.yaw); let any = false; for (const t of this.targets(P.pos, 2)) { const d = flatDist(t.pos, P.pos), a = Math.abs(wrap(yawTo(P.pos, t.pos) - P.yaw)); if (t.dead || d > 1.42 + (t.radius ?? .3) * .5 || a > .8 || Math.abs(t.pos.y - P.pos.y) > 1) continue; const p = V(P.pos.x, P.pos.y + .95, P.pos.z).addScaledVector(f, d - .22); any = true;
      if (t.obj) { this.knock(t, f, true); if (t.dummy) this.fx.straw(p, f, 8); else this.fx.chips(p, V().copy(f).negate(), 5); this.emit('hit', { pos: p, surface: t.surface, heavy: false, target: t }); this.stop(.05); this.shake(.06); continue; }
      const r = t.kicked(P.pos); if (!r) continue; this.emit('hit', { pos: p, surface: 'straw', heavy: true, target: t, kick: true }); this.fx.snow(p, 5, .16); this.stop(r === 'push' ? .035 : r === 'hit' ? .06 : .09); this.shake(r === 'push' ? .05 : .09); if (r === 'heavy') P.push?.addScaledVector(f, -2.5); } return any;
  }
  /** a bandit's blade against the player */
  strikePlayer(e, segs, hot) {
    const P = this.P, low = P.state === 'roll' || P.state === 'sit'; if (P.dead) return; const ghost = P.invulnerable || P.invT > 0, wide = .4 + (e.k.pad ?? 0), T = this.body ??= { pos: P.pos }; T.pos = P.pos; T.height = low ? 1 : 1.72; const p = this.touch(segs, T, wide, ghost || this.hero?.guard ? wide : BODY + (e.k.pad ?? 0), hot.near ??= new Map(), e.cool); if (!p) return; if (Math.abs(wrap(yawTo(e.pos, P.pos) - e.yaw)) > 1.3) return; if (ghost) { hot.done = true; this.hero?.evaded(e); return; } hot.done = true;
    const dir = bladeDir(segs, e.yaw), g = this.hero?.guardAgainst(e, hot, p.clone().lerp(V(P.pos.x, P.pos.y + 1.25, P.pos.z).addScaledVector(fwd(P.yaw), .5), .6), dir); if (g === 'parry' || g === 'block') return; const c = V(P.pos.x, p.y, P.pos.z).lerp(p, .5); c.y = clamp(c.y, P.pos.y + .8, P.pos.y + 1.25); this.wound(e, hot, c, dir, g);
  }
  wound(e, hot, c, dir, g = null) { const P = this.P; if (!P.hurt(hot.dmg * this.level.hurt * rand(.9, 1.1) * (g === 'break' ? .55 : 1), e.pos, { type: 'blade' })) return false; this.fx.ink(c, dir, hot.heavy); this.emit('hit', { pos: c, surface: 'flesh', heavy: hot.heavy, target: P, who: e }); this.stop(hot.heavy ? .08 : .06); this.grantT = this.time + .35; this.hero?.struck(dir, hot); return true; }
  /** a foot or a hand of a bandit */
  strikeBody(e, hot) {
    const P = this.P, d = flatDist(e.pos, P.pos); if (P.dead || d > (hot.body === 'grab' ? 1.15 : 1.45) || Math.abs(wrap(yawTo(e.pos, P.pos) - e.yaw)) > .75 || Math.abs(e.pos.y - P.pos.y) > .9) return; hot.done = true; if (P.invulnerable || P.invT > 0) { this.hero?.evaded(e); return; } const f = fwd(e.yaw), c = V(P.pos.x, P.pos.y + 1, P.pos.z).addScaledVector(f, -.25), H = this.hero;
    if (hot.body === 'kick' && H?.guard && Math.abs(wrap(yawTo(P.pos, e.pos) - P.yaw)) < 1.35) { H.strain(.45); P.useStamina?.(.25); P.push?.addScaledVector(f, 4); this.emit('block', { pos: c, who: P, heavy: true }); this.stop(.05); this.shake(.1); if (H.posture < 1 && P.stamina > .02) return; H.posture = .35; H.setGuard(false); hot = { ...hot, dmg: hot.dmg * .7 }; }
    if (!P.hurt(hot.dmg * this.level.hurt * rand(.9, 1.1), e.pos, { type: hot.body })) return; P.push?.addScaledVector(f, hot.body === 'grab' ? 5.5 : 4); if (hot.body === 'grab') P.stamina = Math.max(0, P.stamina - .3); this.emit('hit', { pos: c, surface: 'straw', heavy: true, target: P, who: e }); this.fx.snow(c, 4, .15); this.stop(.07); this.shake(.12); this.grantT = this.time + .5; H?.struck(f, hot);
  }
  /** an arrow reaches the hero: 'back' (sent back), 'off' (turned aside), true (it struck) or false (it went by) */
  arrowHits(s, p, dir) {
    const P = this.P, e = s.who; if (P.invulnerable || P.invT > 0) { this.hero?.evaded(e); return false; } const hot = { dmg: s.dmg, heavy: false, arrow: true }, g = this.hero?.guardAgainst(e, hot, p, dir); if (g === 'parry') return this.hero.perfect ? 'back' : 'off'; if (g === 'block') return 'off'; const c = V(P.pos.x, clamp(p.y, P.pos.y + .8, P.pos.y + 1.3), P.pos.z).lerp(p, .5); this.wound(e, hot, c, dir, g); return true;
  }
  /** the ground shakes under a massive club */
  quake(p) { const d = p.distanceTo(this.P.pos); this.shake(clamp(.3 - d * .03, 0, .24)); this.noise(p, 12); this.emit('land', { pos: V(p.x, this.G.world.height(p.x, p.z), p.z), surface: 'snow', impact: .9, who: null }); }
  // turns: a few fighters may strike, one blow at a time ; archers have a turn of their own
  request(e, now = false) { const P = this.P, L = this.level; for (const x of this.tokens) if (x.dead || !(x.token > 0 || x.act?.strike || x.pause > 0)) this.tokens.delete(x); if (P.dead || P.invT > .4 || this.hero?.cut?.fixed || this.hero?.lockT > 0 || (this.tokens.size >= (this.enemies.filter(x => x.aware && x.far < 12 && x.role !== 'bow').length >= 4 ? L.crowd : L.tokens) && !this.tokens.has(e))) return false; const n = this.enemies.filter(x => x.aware && x.far < 12).length, gap = (now ? .45 : n > 2 ? .85 : n > 1 ? .75 : .4) * L.gap; if (this.time - this.grantT < gap) return false; const back = Math.abs(wrap(yawTo(P.pos, e.pos) - (P.camYaw + Math.PI))) > 1.35; if (back && !now && Math.random() < .7) return false; this.tokens.add(e); this.grantT = this.time; return true; }
  release(e) { this.tokens.delete(e); e.token = 0; }
  requestShot(e) { if (this.archer && !this.archer.dead && this.archer.aware && this.archer !== e) return false; if (this.P.dead || this.time - this.shotT < 1.3 * this.level.gap || !this.lane(e)) return false; this.archer = e; return true; }
  releaseShot(e) { if (this.archer === e) { this.archer = null; this.shotT = this.time; } }
  /** no friend on the way of the arrow */
  lane(e) { const P = this.P, y = yawTo(e.pos, P.pos), d = flatDist(e.pos, P.pos); for (const o of this.enemies) if (o !== e && o.far < 30) { const q = flatDist(o.pos, e.pos); if (q < d && Math.abs(o.pos.y - e.pos.y) < 1.2 && Math.abs(Math.sin(wrap(yawTo(e.pos, o.pos) - y))) * q < .55 && Math.cos(yawTo(e.pos, o.pos) - y) > 0) return false; } return this.col.clear(V(e.pos.x, e.pos.y + 1.5, e.pos.z), V(P.pos.x, P.pos.y + 1.2, P.pos.z)); }
  rally(e, loud = 0) { for (const o of this.enemies) if (o !== e && !o.aware && !o.cowed && !o.yielded && o.pos.distanceTo(e.pos) < Math.max(loud, o.group === e.group ? 16 : 9)) { const t = rand(.35, 1.1); o.alert = Math.max(o.alert, .6); o.lastSeen.copy(this.P.pos); if (o.state === 'idle') { o.state = 'suspect'; o.wait = 9; o.inspect = 0; } (this.calls ??= []).push([this.time + t, o]); } }
  noise(pos, loud) { for (const e of this.enemies) if (e.far < loud * 1.3 + 4) e.hear(pos, loud); }
  died(e) { this.enemies = this.enemies.filter(x => x !== e); this.tokens.delete(e); e.diedAt = this.time; this.releaseShot(e); this.emit('enemy.death', { enemy: e, silent: !!e.silent }); if (!e.silent) { this.P.heal?.(7); this.noise(e.pos, 9); if (e.role === 'chief') for (const o of this.enemies) if (o.aware && o.pos.distanceTo(e.pos) < 26) o.scare(e.pos); } else for (const o of this.enemies) if (!o.aware && o.pos.distanceTo(e.pos) < 14 && Math.abs(wrap(yawTo(o.pos, e.pos) - o.yaw)) < 1.1 && this.col.clear(V(o.pos.x, o.pos.y + 1.6, o.pos.z), V(e.pos.x, e.pos.y + 1, e.pos.z))) { o.lastSeen.copy(e.pos); o.notice(.7, .95); } }
  revive(dt) { const c = this.calls; if (c?.length) this.calls = c.filter(([t, o]) => { if (this.time < t) return true; if (!o.dead) o.spot(true); return false; }); this.revT = (this.revT ?? 3) - dt; if (this.revT > 0) return; this.revT = 3; this.clock(); for (const e of this.all) if (e.dead && !e.guest && this.time - e.diedAt > REVIVE && flatDist(e.home, this.P.pos) > 75) { e.silent = false; e.reset(); this.enemies.push(e); } }

  // ------------------------------------------------------------------ crowd
  separation(e, out) { out.set(0, 0, 0); for (const o of this.enemies) { if (o === e || Math.abs(o.pos.x - e.pos.x) > 1.6 || Math.abs(o.pos.z - e.pos.z) > 1.6) continue; const d = flatDist(o.pos, e.pos), w = 1.45 - d; if (w > 0 && d > .001) { out.x += (e.pos.x - o.pos.x) / d * w * 1.5; out.z += (e.pos.z - o.pos.z) / d * w * 1.5; } } return out.multiplyScalar(.4); }
  /** where to circle: the first to arrive stays in front, the others spread to the sides, the quick ones behind. -1 | 0 | 1, or null = no preference */
  crowd(e) {
    const P = this.P, L = this.enemies.filter(o => o.aware && !o.act?.strike && o.role !== 'bow' && o.far < 8).sort((a, b) => a.i - b.i); if (L.length < 2) return null; const face = P.camYaw + Math.PI, a = wrap(yawTo(P.pos, e.pos) - face), slots = [0, 1.15, -1.15, 1.9, -1.9, 2.6]; if (e.role === 'knife') slots.unshift(2.2 * (e.i % 2 ? 1 : -1));
    const taken = new Set(); let mine = 0; for (const o of L) { const p = wrap(yawTo(P.pos, o.pos) - face); let b = 0, bd = 9; slots.forEach((s, i) => { const d = Math.abs(wrap(s - p)) + (taken.has(i) ? 9 : 0); if (d < bd) { bd = d; b = i; } }); taken.add(b); if (o === e) { mine = slots[b]; break; } } const g = wrap(mine - a); return Math.abs(g) < .22 ? 0 : -Math.sign(g);
  }
  /** nobody stands inside the player */
  bodies() { const P = this.P; if (P.dead || P.script) return; for (const e of this.enemies) { if (e.far > 2 || e.held || e.down > 0 || Math.abs(e.pos.y - P.pos.y) > 1.4) continue; const d = flatDist(e.pos, P.pos), m = .78; if (d >= m) continue; const f = d > .01 ? V((e.pos.x - P.pos.x) / d, 0, (e.pos.z - P.pos.z) / d) : fwd(P.yaw), q = e.pos.clone().addScaledVector(f, m - d).setY(e.pos.y + .3); this.col.capsule(q, e.radius, 1.4); e.pos.x = q.x; e.pos.z = q.z; const left = m - flatDist(e.pos, P.pos); if (left > .02) P.push?.addScaledVector(f, -left * 6); } }

  // ------------------------------------------------------------------ props
  knock(t, dir, heavy) { const l = Math.hypot(dir.x, dir.z) || 1; t.ax.set(dir.z / l, 0, -dir.x / l); t.wv += (t.dummy ? 2.4 : .75) * (heavy ? 1.6 : 1); t.moving = true; }
  /** a damped swing around the foot, written into the instanced pool */
  wobble(dt) { for (const t of this.props) { if (!t.moving) continue; const k = t.dummy ? 170 : 420, c = t.dummy ? 3.6 : 11; for (let i = 0; i < 3; i++) { t.wv += (-k * t.wobble - c * t.wv) * dt / 3; t.wobble = clamp(t.wobble + t.wv * dt / 3, -.4, .4); } if (Math.abs(t.wobble) < .0008 && Math.abs(t.wv) < .02) { t.moving = false; t.wobble = t.wv = 0; } if (!t.pool) continue; const p = t.obj.pos; mt.makeRotationFromQuaternion(mq.setFromAxisAngle(t.ax, t.wobble)); mt.setPosition(p).multiply(new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z)).multiply(t.obj.matrix).toArray(t.pool.mat, t.obj.i * 16); } }
  fireNear(p, r) { for (const f of this.G.world.fires) if (f.on !== false && Math.hypot(f.pos.x - p.x, f.pos.z - p.z) < r && Math.abs(f.pos.y - p.y) < 3) return f; return null; }
  litBy(p) { if (this.time - this.litT > .25) { this.litT = this.time; this.isLit = this.G.world.lamps.some(l => l.on && l.pos.distanceTo(p) < l.radius * .8); } return this.isLit; }
  /** the snow that covers a body */
  mound() { if (!this.moundGeo) { const g = new THREE.SphereGeometry(1, 28, 12, 0, 6.2832, 0, 1.5708), p = g.attributes.position, c = new Float32Array(p.count * 3).fill(1); for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), n = 1 + .1 * Math.sin(x * 4.1 + z * 2.3) + .07 * Math.sin(z * 6.7 - x * 3); p.setXYZ(i, x * .62 * n, Math.pow(Math.max(0, y), 1.35) * .36 * (1 + .25 * Math.sin(z * 3.4 + 1)), z * 1.42 * n); } g.computeVertexNormals(); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); this.moundGeo = g; } const m = new THREE.Mesh(this.moundGeo, gameMaterial(new THREE.MeshStandardMaterial({ name: 'snow_cap', color: 0xffffff }), { name: 'snow_cap' })); m.receiveShadow = true; this.G.scene.add(m); return m; }
}
/** direction of the edge at the middle of the sweep */
function bladeDir(segs, yaw) { const a = segs[0].b, b = segs.at(-1).b, d = V().subVectors(b, a); return d.lengthSq() < 1e-4 ? fwd(yaw) : d.normalize(); }
export async function create(G) { return new Combat(G).init(); }
