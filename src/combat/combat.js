// The fight: owns the bandits (enemy.js), the player's sword (hero.js) and the effects (fx.js), and settles who touches whom.
//
// WHAT OTHER SYSTEMS MAY USE (G.combat = C)
//  C.active            a fight is going on (event combat{on} when it changes)
//  C.enemies           living bandits: { pos (feet), yaw, health, maxHealth, posture 0..1 (1 = broken, open to an execution), broken (seconds left), alert 0..1 (1 = has seen the player), aware, state, name, kind, far (metres), height }
//  C.all               the same with the dead ones ({ dead: true })
//  C.hint              what the attack button would do right now, or null: { type 'assassinate' | 'execute' | 'drop', target, text }. Also sent as prompt{ text, key: 'attack', source: 'combat' }, then prompt null
//  C.blocking          the player holds his guard          C.dummies  [{ pos, wobble }]
//  C.reset()           everybody alive again at home (new game)
//  C.wake()            leaves the 'dead' state at once (the interface does it through P.respawn(); otherwise after 14 s)       C.safe = { pos, yaw } where the player wakes up: the last lamp he lit, else the spawn
//  extra events        telegraph{pos,heavy,enemy} (a blow is coming), enemy.broken{enemy} ; hit / block / swing / draw / sheathe carry `who` for the bandits ; hit.kill, hit.silent, enemy.death.silent
import * as THREE from 'three';
import { Enemy } from './enemy.js';
import { Hero } from './hero.js';
import { FX } from './fx.js';
import { gameMaterial } from '../render/materials.js';
import { wallSurface } from '../player/parkour.js';
import { V, clamp, wrap, flatDist, yawTo, fwd, axisDistance, rand } from './util.js';
const PROPS = { dummy_a: [.34, 1.75, 'straw'], barrel_a: [.42, .95, 'wood'], crate_a: [.5, .82, 'wood'] }, REVIVE = 1500, pt = V(), best = V(), axis = V(), mt = new THREE.Matrix4(), mq = new THREE.Quaternion();

class Combat {
  constructor(G) { this.G = G; this.P = G.player; this.col = G.world.col; this.time = 0; this.dt = 0; this.fx = new FX(G); this.enemies = []; this.all = []; this.active = false; this.calm = 9; this.tokens = new Set(); this.grantT = -9; this.stopT = 0; this.slowT = 0; this.slowK = 1; this.props = []; this.lit = []; this.litT = 0; this.shown = null; this.deathT = -1; this.safe = null; this.blocking = false; this.hint = null; }
  async init() {
    const G = this.G, W = G.world; for (const o of W.objects) { const p = PROPS[o.name]; if (!p) continue; const pool = W.pools.find(q => q.name === o.name); this.props.push({ obj: o, pos: o.pos, radius: p[0] * o.s, height: p[1] * o.s, surface: p[2], dummy: o.name === 'dummy_a', prop: o.name !== 'dummy_a', wobble: 0, wv: 0, ax: V(1, 0, 0), pool, eye: 1.4 }); } this.dummies = this.props.filter(p => p.dummy);
    if (this.P?.actor) this.hero = new Hero(this); else console.warn('[combat] no player');
    this.all = await Promise.all((W.layout.enemies ?? []).map((s, i) => new Enemy(this, s, i).init())); this.enemies = this.all.slice();
    const E = G.events; E.on('step', d => { if (d.who === this.P) this.noise(d.pos, d.speed > 5 ? 10 : d.speed > 2.6 ? 3.6 : 1.4); }); E.on('land', d => this.noise(d.pos, 3 + 9 * (d.impact ?? .3))); E.on('roll', d => this.noise(d.pos, 5)); E.on('bell', d => this.noise(d.pos, 40));
    E.on('lamp', ({ lamp, on }) => { const P = this.P; if (on && P && G.state === 'play' && lamp.pos.distanceTo(P.pos) < 3.2 && P.grounded) this.safe = { pos: P.pos.clone(), yaw: P.yaw }; }); E.on('death', () => { this.deathT = 0; this.slow(.35, .9); this.tokens.clear(); }); E.on('respawn', () => this.back());
    E.on('state', ({ to }) => { if (to !== 'play') { this.stopT = this.slowT = 0; G.timeScale = 1; } if (to === 'dead' && !G.manual) { clearTimeout(this.timer); this.timer = setTimeout(() => this.wake(), 14000); } }); return this;
  }
  emit(n, d) { this.G.events.emit(n, d); }

  // ------------------------------------------------------------------ frame
  update(dt) {
    const G = this.G, P = this.P; this.time += dt; this.dt = dt; this.timeWarp(G.dt || dt); if (!P) return;
    this.hero?.update(dt); this.hero?.sweep(dt); for (const e of this.all) { e.restore?.(); e.update(dt); if (!e.dead && !e.sleeping) e.attackFrame(dt); }
    this.bodies(); this.wobble(dt); this.revive(dt); this.fx.update(dt); this.blocking = !!this.hero?.guard; this.hint = this.hero?.hint ?? null; this.prompt();
    const on = !P.dead && this.enemies.some(e => e.aware && e.far < 30); this.calm = on ? 0 : this.calm + dt; const act = on || (this.active && this.calm < 2.6 && !P.dead); if (act !== this.active) { this.active = act; this.emit('combat', { on: act }); }
    if (this.deathT >= 0) { this.deathT += dt; if (P.dead) P.deadT = Math.min(P.deadT ?? 0, 5); if (this.deathT > 2.3) { this.deathT = -1; G.setState('dead'); } }
  }
  /** hit stop and slow motion, measured in real seconds */
  timeWarp(real) { this.stopT -= real; this.slowT -= real; this.G.timeScale = this.stopT > 0 ? .035 : this.slowT > 0 ? this.slowK : 1; }
  stop(s) { this.stopT = Math.max(this.stopT, s); } slow(s, k) { if (this.slowT > s) return; this.slowT = s; this.slowK = k; } shake(a) { this.P?.camera?.shake?.(a); }
  ribbonFor() { return this.fx.ribbon(); }
  prompt() { const h = this.hint, k = h ? h.type + h.target.i : null; if (k === this.shown) return; this.shown = k; this.emit('prompt', h ? { text: h.text, key: 'attack', source: 'combat' } : null); }
  /** back to the last safe place; the bandits go home and heal, the dead stay dead */
  wake() { const P = this.P; if (!P?.dead && this.G.state !== 'dead') return; P.respawn(); }
  /** after any respawn, ours or the one asked for in the interface */
  back() {
    const G = this.G, P = this.P, s = this.safe; clearTimeout(this.timer); this.deathT = -1; if (s) P.teleport(s.pos.x, s.pos.y, s.pos.z, s.yaw); for (const e of this.enemies) { e.act = null; e.held = false; e.setBlock(false); e.reset(); } this.calls = []; this.tokens.clear();
    if (this.active) { this.active = false; this.emit('combat', { on: false }); } G.sky?.skip?.(4, .5); if (G.state === 'dead') G.setState('play');
  }
  reset() { this.tokens.clear(); this.calls = []; this.grantT = -9; for (const e of this.all) e.reset(); this.enemies = this.all.slice(); this.safe = null; }

  // ------------------------------------------------------------------ who touches whom
  targets(p, max) { const out = []; for (const e of this.enemies) if (e.pos.distanceTo(p) < max + 1) out.push(e); for (const d of this.props) if (Math.abs(d.pos.x - p.x) < max && Math.abs(d.pos.z - p.z) < max) out.push(d); return out; }
  nearest(p, max, aware = false) { let b = null, bd = max; for (const e of this.enemies) { if (aware && !e.aware) continue; const d = e.pos.distanceTo(p); if (d < bd) { bd = d; b = e; } } return b; }
  touch(segs, t, pad) { let d0 = 9; for (const s of segs) { const d = axisDistance(s, t.pos, .15, (t.height ?? 1.7) - .1, pt); if (d < d0) { d0 = d; best.copy(pt); } } return d0 < (t.radius ?? .32) + pad ? best.clone() : null; }
  /** the player's blade during the open part of a cut */
  strikeWorld(cut, segs) {
    const P = this.P, dir = bladeDir(segs, P.yaw), f = fwd(P.yaw), flat = V(dir.x, 0, dir.z).multiplyScalar(.5).add(f), dmg = cut.dmg * (cut.tired ? .6 : 1) * rand(.93, 1.07);
    for (const t of this.targets(P.pos, 3.4)) {
      if (cut.hit.has(t) || t.dead) continue; const p = this.touch(segs, t, t.prop ? .02 : .14); if (!p) continue; cut.hit.add(t); if (Math.abs(wrap(yawTo(P.pos, t.pos) - P.yaw)) > 1.7) continue; const heavy = !!(cut.heavy || cut.strong);
      if (t.obj) { this.knock(t, flat, heavy); if (t.dummy) { this.fx.straw(p, flat.clone().multiplyScalar(.6), heavy ? 22 : 14); this.shake(heavy ? .08 : .045); this.stop(heavy ? .075 : .05); } else { this.fx.chips(p, V().copy(flat).negate(), 9); this.stop(.04); this.shake(.04); } this.emit('hit', { pos: p, surface: t.surface, heavy, target: t }); continue; }
      const c = V(t.pos.x, clamp(p.y, t.pos.y + .85, t.pos.y + 1.32), t.pos.z).lerp(p, .45), r = t.hit({ dmg, from: P.pos, heavy: !!cut.heavy, strong: !!cut.strong, point: c, dir });
      if (r === 'block') { this.fx.sparks(p, V().copy(f).negate().add(V(0, .4, 0)), heavy ? 22 : 15); this.emit('block', { pos: p, who: t, heavy }); this.emit('hit', { pos: p, surface: 'metal', heavy, target: t }); this.stop(.05); this.shake(.06); P.push?.addScaledVector(f, -1.6); if (cut.handle && !heavy) { cut.next += .22; this.hero.combo = 0; } }
      else if (r) { this.fx.ink(c, dir, heavy); this.emit('hit', { pos: c, surface: 'flesh', heavy, target: t, kill: t.dead }); this.stop(t.dead ? .1 : heavy ? .085 : .06); this.shake(heavy ? .11 : .065); if (t.dead && !this.enemies.some(e => e.aware)) this.slow(.6, .35); }
    }
    if (!cut.wall && !cut.hit.size) { const s = segs.at(-1), d = V().subVectors(s.b, s.a), l = d.length(); d.divideScalar(l); const h = this.col.raycast(s.a, d, l * .93, { terrain: false, filter: it => !PROPS[it.kind] }); if (h) { cut.wall = true; const stone = wallSurface(h.item) === 'stone'; if (stone) this.fx.sparks(h.point, h.normal, 9, .7); else this.fx.chips(h.point, h.normal, 6); this.emit('hit', { pos: h.point.clone(), surface: stone ? 'metal' : 'wood', heavy: false, target: null }); this.shake(.035); } }
  }
  /** a bandit's blade against the player */
  strikePlayer(e, segs, hot) {
    const P = this.P, low = P.state === 'roll' || P.state === 'sit'; if (P.dead) return; const p = this.touch(segs, { pos: P.pos, radius: .3, height: low ? 1 : 1.72 }, .1); if (!p) return; if (Math.abs(wrap(yawTo(e.pos, P.pos) - e.yaw)) > 1.3) return; if (P.invulnerable || P.invT > 0) { hot.done = true; return; } hot.done = true;
    const g = this.hero?.guardAgainst(e, hot, p.clone().lerp(V(P.pos.x, P.pos.y + 1.25, P.pos.z).addScaledVector(fwd(P.yaw), .5), .6)); if (g === 'parry' || g === 'block') return; const dmg = hot.dmg * rand(.9, 1.1) * (g === 'break' ? .55 : 1); if (!P.hurt(dmg, e.pos, { type: 'blade' })) return;
    const dir = bladeDir(segs, e.yaw), c = V(P.pos.x, p.y, P.pos.z).lerp(p, .5); c.y = clamp(c.y, P.pos.y + .8, P.pos.y + 1.25); this.fx.ink(c, dir, hot.heavy); this.emit('hit', { pos: c, surface: 'flesh', heavy: hot.heavy, target: P, who: e }); this.stop(.06); this.grantT = this.time + .35;
  }
  // at most two attackers, one blow at a time
  request(e, now = false) { const P = this.P; for (const x of this.tokens) if (x.dead || !(x.token > 0 || x.act?.strike)) this.tokens.delete(x); if (P.dead || P.invT > .4 || this.hero?.cut?.fixed || this.tokens.size >= 2) return false; const n = this.enemies.filter(x => x.aware && x.far < 12).length, gap = now ? .45 : n > 2 ? .85 : n > 1 ? .75 : .4; if (this.time - this.grantT < gap) return false; const back = Math.abs(wrap(yawTo(P.pos, e.pos) - (P.camYaw + Math.PI))) > 1.35; if (back && !now && Math.random() < .7) return false; this.tokens.add(e); this.grantT = this.time; return true; }
  release(e) { this.tokens.delete(e); e.token = 0; }
  rally(e) { for (const o of this.enemies) if (o !== e && !o.aware && o.pos.distanceTo(e.pos) < (o.group === e.group ? 26 : 13)) { const t = rand(.35, 1.1); o.alert = Math.max(o.alert, .6); o.lastSeen.copy(this.P.pos); if (o.state === 'idle') { o.state = 'suspect'; o.wait = 9; o.inspect = 0; } (this.calls ??= []).push([this.time + t, o]); } }
  noise(pos, loud) { for (const e of this.enemies) if (e.far < loud * 1.3 + 4) e.hear(pos, loud); }
  died(e) { this.enemies = this.enemies.filter(x => x !== e); this.tokens.delete(e); e.diedAt = this.time; this.emit('enemy.death', { enemy: e, silent: !!e.silent }); if (!e.silent) { this.P.heal?.(7); this.noise(e.pos, 9); } else for (const o of this.enemies) if (!o.aware && o.pos.distanceTo(e.pos) < 14 && Math.abs(wrap(yawTo(o.pos, e.pos) - o.yaw)) < 1.1 && this.col.clear(V(o.pos.x, o.pos.y + 1.6, o.pos.z), V(e.pos.x, e.pos.y + 1, e.pos.z))) { o.lastSeen.copy(e.pos); o.notice(.7, .95); } }
  revive(dt) { const c = this.calls; if (c?.length) this.calls = c.filter(([t, o]) => { if (this.time < t) return true; if (!o.dead) o.spot(true); return false; }); this.revT = (this.revT ?? 3) - dt; if (this.revT > 0) return; this.revT = 3; for (const e of this.all) if (e.dead && this.time - e.diedAt > REVIVE && e.home.distanceTo(this.P.pos) > 75) { e.silent = false; e.reset(); this.enemies.push(e); } }

  // ------------------------------------------------------------------ crowd
  separation(e, out) { out.set(0, 0, 0); for (const o of this.enemies) { if (o === e || Math.abs(o.pos.x - e.pos.x) > 1.6 || Math.abs(o.pos.z - e.pos.z) > 1.6) continue; const d = flatDist(o.pos, e.pos), w = 1.45 - d; if (w > 0 && d > .001) { out.x += (e.pos.x - o.pos.x) / d * w * 1.5; out.z += (e.pos.z - o.pos.z) / d * w * 1.5; } } return out.multiplyScalar(.4); }
  /** side to circle towards so that the bandits spread around the player; 0 = no preference */
  crowd(e) { const P = this.P, a = yawTo(P.pos, e.pos); let s = 0; for (const o of this.enemies) if (o !== e && o.aware && o.far < 7) { const d = wrap(a - yawTo(P.pos, o.pos)); if (Math.abs(d) < .8) s += Math.sign(d) || 1; } return -Math.sign(s); }
  /** nobody stands inside the player */
  bodies() { const P = this.P; if (P.dead || P.script) return; for (const e of this.enemies) { if (e.far > 2 || e.held || Math.abs(e.pos.y - P.pos.y) > 1.4) continue; const d = flatDist(e.pos, P.pos), m = .78; if (d >= m) continue; const f = d > .01 ? V((e.pos.x - P.pos.x) / d, 0, (e.pos.z - P.pos.z) / d) : fwd(P.yaw), q = e.pos.clone().addScaledVector(f, m - d).setY(e.pos.y + .3); this.col.capsule(q, e.radius, 1.4); e.pos.x = q.x; e.pos.z = q.z; const left = m - flatDist(e.pos, P.pos); if (left > .02) P.push?.addScaledVector(f, -left * 6); } }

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
