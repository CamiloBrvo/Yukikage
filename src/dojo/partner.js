// Whoever crosses wooden swords with the hero: the body of an inhabitant (src/life), the legs, the blows and the head of a bandit (src/combat). He counts touches instead of wounds, cannot die, and goes back to his day afterwards.
import * as THREE from 'three';
import { Enemy } from '../combat/enemy.js';
import { Blade, V, clamp, wrap, yawTo, flatDist, fwd, timing, pick, sm, rootAt } from '../combat/util.js';
import { addClips } from '../player/actor.js';
import { build } from '../life/people-kit.js';
const X = new THREE.Vector3(1, 0, 0), q = new THREE.Quaternion(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), v1 = V(), v2 = V(), UP = V(0, 1, 0);
const still = () => {};

export class Partner extends Enemy {
  constructor(D, person, sheet = {}) {
    super(D.C, { kind: 'bandit_a', role: 'sword', x: 0, z: 0, y: 0, group: 'dojo' }, D.C.nextId = (D.C.nextId ?? 0) + 1); Object.assign(this, { D, person, dojo: true, guest: true, name: person.label, drill: null, mute: true, nodT: 9, canCrack: false, landed: false, nick: person.id }); this.k = this.base = { ...this.k, armor: false, tough: 1.6, tempo: .8, run: 3.4, walk: 1.2, ...sheet };
  }
  /** waits until the body has been woven, then takes it */
  static async body(n) { n.attach?.(); for (let i = 0; i < 400 && !(n.actor && [0, 1, 2].some(l => n.actor.has(l))); i++) { build(5); await new Promise(r => setTimeout(r, 16)); } return n.actor ?? null; }
  async init() {
    const n = this.person, a = this.actor = n.actor; this.mine = { clips: a.anim.clips, meta: a.anim.meta, onStep: a.anim.onStep }; a.anim.clips = new Map(a.anim.clips); await addClips(a, 'anims_combat'); this.anim = a.anim; a.anim.onStep = f => this.footstep(f); n.props?.(null); n.dress?.(null); n.uncover?.(); if (n.saved) { a.bones.head.quaternion.copy(n.saved); n.saved = null; } a.hold?.(null);
    this.springs = { reset: still, update: still }; this.pose = null; this.saya = null; this.sticks = new Map(); this.gear = { node: null, left: null, drawn: false, arm: v => { for (const s of this.sticks.values()) s.visible = v && s === this.gear.node; a.beat++; }, update: still }; this.arm('bokken'); this.ribbon = null; a.show(true); a.root.visible = true; a.setLod(0); a.shade?.(true); a.anim.stopUpper(0); return this;
  }
  /** what he holds: 'bokken' | 'lance' | 'masse' (all of wood) */
  arm(kind) { let s = this.sticks.get(kind); if (!s) { s = this.D.stick(kind); this.actor.bones.weapon_R.add(s); this.sticks.set(kind, s); } this.gear.node = s; this.actor.flush(); s.updateWorldMatrix(true, true); this.blade = new Blade(s, kind === 'lance' ? .85 : kind === 'masse' ? .3 : .13); this.k = this.base = { ...this.base, idle: kind === 'lance' ? 'sp_idle' : kind === 'masse' ? 'club_idle' : undefined, weapon: undefined }; this.gear.arm(this.armed); }
  stand(p, yaw) { this.home.copy(p); this.spec.x = p.x; this.spec.z = p.z; this.spec.y = p.y; this.reset(); this.health = Infinity; this.maxHealth = 100; this.yaw = this.wantYaw = yaw; this.place(0); }
  /** looks on, unarmed: neither a target nor a threat */
  watch() { this.stopBlow(); this.act = null; this.setBlock(false); this.drill = null; this.mute = true; this.aware = false; this.yielded = true; this.state = 'watch'; this.pause = 0; this.broken = this.open = this.down = 0; this.posture = 0; this.C.release(this); this.setArmed(false); if (this.C.P.lockTarget === this) this.C.P.lockTarget = null; }
  /** ready to fight, or to follow the drill of a lesson */
  rise(drill = null) { this.stopBlow(); this.yielded = false; this.aware = true; this.alert = 1; this.lost = 0; this.state = 'fight'; this.markT = 9; this.drill = drill; this.mute = false; this.wantCall = false; this.cd = 1; this.lastSeen.copy(this.C.P.pos); if (!this.armed) this.setArmed(true); this.C.P.lockTarget ??= this; }
  /** state of the one who looks on */
  watch_(dt) { this.wantYaw = yawTo(this.pos, this.C.P.pos); }
  update(dt) { if (this.state === 'watch') { this.want ??= V(); this.want.set(0, 0, 0); this.far = this.pos.distanceTo(this.C.P.pos); this.stepAct(dt); if (!this.act) this.watch_(dt); this.move(dt); this.animate(dt); this.place(dt); return; } this.health = Infinity; super.update(dt); }
  fight(dt) { this.sees = true; this.lost = 0; this.lastSeen.copy(this.C.P.pos); if (this.drill) return this.drill(this, dt); super.fight(dt); }

  // ------------------------------------------------------------------ the body
  restore() { if (this.saved) { this.actor.bones.head.quaternion.copy(this.saved); this.saved = null; } }
  nod() { this.nodT = 0; }
  place(dt) {
    const a = this.actor, r = a.root, h = a.bones.head, P = this.C.P; r.visible = true; r.position.copy(this.pos); if (this.act?.lift) r.position.y += rootAt(this.anim, this.act.name, this.act.t, 2) * .75; r.rotation.set(0, this.yaw, 0); this.nodT += dt; const nod = this.nodT < .8 ? Math.sin(this.nodT / .8 * Math.PI) * .36 : 0, to = P && !this.act ? clamp(wrap(yawTo(this.pos, P.pos) - this.yaw), -1, 1) : 0; this.headY = (this.headY ?? 0) + (to - (this.headY ?? 0)) * (1 - Math.exp(-6 * dt));
    if (h && !this.saved && (nod || Math.abs(this.headY) > .02)) { this.saved = h.quaternion.clone(); h.parent.updateWorldMatrix(true, false); h.parent.matrixWorld.decompose(v1, q1, v2); q2.copy(q1).invert(); q.setFromAxisAngle(UP, this.headY * .8).multiply(new THREE.Quaternion().setFromAxisAngle(X.set(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), nod)); h.quaternion.premultiply(q1).premultiply(q).premultiply(q2); } a.flush();
  }
  move(dt) { super.move(dt); const R = this.D.ses?.ring; if (R && !this.act && (!this.mute || this.D.ses.phase === 'pause')) { const l = this.D.local(this.pos), x = clamp(l.x - R.x, -R.hx + .35, R.hx - .35) + R.x, z = clamp(l.z - R.z, -R.hz + .35, R.hz - .35) + R.z; if (Math.abs(x - l.x) + Math.abs(z - l.z) > .001) { const w = this.D.at(x, l.y, z); this.pos.x = w.x; this.pos.z = w.z; } } }

  // ------------------------------------------------------------------ touches. Never 'flesh': no blood, no wound
  hit(o) {
    if (this.mute || this.yielded) return null; if (this.turnsAside(o)) return 'block'; const C = this.C, front = Math.abs(wrap(yawTo(this.pos, o.from) - this.yaw)) < 1.25, id = o.sure ? 'finisher' : C.hero?.cut?.id ?? '', plain = !o.sure && !o.heavy && !/^(counter|riposte|rise|iai)/.test(id);
    if (!this.drill && plain) { // a duel: what he has decided goes through a light cut, and he reads the plain ones, the more so the better he is
      if (this.act?.armor && !(this.broken > 0)) { this.D.sound('hit_wood', this.pos, .5, 1.3); return 'block'; } if (!this.act && !this.blocking && front && !(this.broken > 0) && !(this.open > 0) && Math.random() < (this.k.read ?? 0)) this.setBlock(true); } if (this.blocking && front && !o.sure) { const r = super.hit({ ...o, dmg: 0 }); this.D.happen('guarded', { e: this, id, stance: o.stance, result: r }); return r; }
    const p = o.point ?? V(this.pos.x, this.pos.y + 1.15, this.pos.z), back = fwd(yawTo(o.from, this.pos)); if (o.dir) this.dir.copy(o.dir); this.hitT = 0; this.stopBlow(); this.setBlock(false); this.broken = 0; this.posture = Math.max(0, this.posture - .4); this.push.addScaledVector(back, o.heavy ? 4 : 2.6); this.do(o.heavy || o.sure ? 'stagger' : this.flinch(front), { fade: .05, speed: 1, dur: o.heavy || o.sure ? .95 : null });
    this.D.wood(p, back, o.heavy); C.stop(o.heavy ? .08 : .055); C.shake(o.heavy ? .08 : .05); this.D.happen('touch', { e: this, id, stance: o.stance, heavy: !!o.heavy }); return null;
  }
  /** a lesson where the hero has to wait (drill.turns): plain cuts glance off, and nothing the master has begun is stopped by them */
  turnsAside(o) {
    const id = this.C.hero?.cut?.id ?? ''; if (!this.drill?.turns || o.sure || o.heavy || /^(counter|riposte|rise|iai|heavy|leap)/.test(id) || this.open > 0 || this.broken > 0 || this.act?.name === 'stagger') return false;
    if (!this.act) { this.setBlock(true); this.turnT = .35; } this.D.sound('hit_wood', this.pos, .6, 1.2); this.D.happen('guarded', { e: this, id, stance: o.stance, result: 'block' }); return true;
  }
  kicked(from) { if (this.mute) return null; const r = super.kicked(from); this.health = Infinity; this.D.happen('kicked', { e: this, result: r }); return r; }
  parried(perfect) { this.landed = true; super.parried(perfect); }
  crack() { if (this.canCrack) { super.crack(); this.broken = 4; return; } this.posture = 0; this.unguard(1.2); }
  riposte() { if (this.drill || !super.riposte()) return false; if (this.act?.strike && Math.random() < (this.k.read ?? 0)) this.act.armor = this.act.answer = true; return true; }
  /** the last lesson: same guard, faster, longer rows. The place where he gathers himself cannot be used against him */
  rage() { super.rage(); this.k.guard = this.base.guard; }
  /** in a lesson a blade that passes close to a fresh side step counts as avoided at the last moment: the opening is easier to find than in a fight */
  attackFrame(dt) { const k = this.k, P = this.C.P; k.pad = this.drill && P.invT > 0 && this.C.hero.dodgeT < .3 ? .42 : 0; super.attackFrame(dt); k.pad = 0; }
  blow(a, b, n) { if (n === 'swing') this.landed = false; if (/^hit1?_end$/.test(n) && this.act === a && !(n === 'hit1_end')) { const r = !!b.red; this.D.later(.12, () => this.D.happen('over', { e: this, red: r, landed: this.landed, dodged: (this.C.hero?.dodgeT ?? 9) < 1.1 })); } super.blow(a, b, n); }
  die() { this.held = false; if (this.pair) this.endPair(); this.hit({ from: this.C.P.pos, heavy: true, sure: true, dmg: 0 }); }
  nerve() {} surrender() { this.lose = false; } scare() {} mock() {} forget() {} hear() {} callHelp() { this.wantCall = false; return false; }

  /** the inhabitant again: same body, his own clips, and he walks back to what he was doing */
  leave() {
    const C = this.C, n = this.person, a = this.actor; this.restore(); this.stopBlow(); this.act = null; C.release(this); C.releaseShot(this); C.all = C.all.filter(e => e !== this); C.enemies = C.enemies.filter(e => e !== this); if (C.P.lockTarget === this) C.P.lockTarget = null; if (this.ribbon) { this.ribbon.mesh.removeFromParent(); this.ribbon.g.dispose(); C.fx.ribbons = C.fx.ribbons.filter(r => r !== this.ribbon); }
    if (!a) return; for (const s of this.sticks?.values() ?? []) s.removeFromParent(); a.anim.stopUpper(.2); a.anim.play('idle', { fade: .3, loop: true }); a.anim.clips = this.mine.clips; a.anim.meta = this.mine.meta; a.anim.onStep = this.mine.onStep; a.beat++; n.pos.copy(this.pos); if (n.w) n.w.yaw = n.w.want = this.yaw;
  }
}

// ------------------------------------------------------------------ drills: how a partner behaves while one thing is being taught
const near = (e, want, dt) => { const P = e.C.P, d = flatDist(e.pos, P.pos); e.wantYaw = yawTo(e.pos, P.pos); if (d > want + .35) e.walkTo(P.pos, d > 4 ? e.k.run : 1.7, want); else if (d < want - .55) e.walkAway(P.pos, 1.3); return d; };
/** strikes in turn, at the pace of the lesson. o: { ids, gap, tempo, feint } read each time, so that a lesson can slow down */
export const striker = o => Object.assign((e, dt) => {
  if (e.turnT > 0 && (e.turnT -= dt) <= 0) e.setBlock(false); const S = e.D.ses, slow = S?.slow ?? 1; e.k = { ...e.base, tempo: (o.tempo ?? .7) * slow }; if (e.pause > 0) { e.pause -= dt; if (e.pause <= 0 && e.plan.length) { e.strike(); e.trick = 0; } return; } e.cd -= dt; const d = near(e, 1.95, dt); if (S?.rest || e.cd > 0 || d > 2.45 || Math.abs(wrap(e.wantYaw - e.yaw)) > .35) return;
  const id = o.ids[Math.floor(Math.random() * o.ids.length)]; e.plan = [id]; e.strike(); e.cd = (o.gap ?? 1.5) / slow; if (o.feint && Math.random() < o.feint && e.act) { e.plan = [id]; e.trick = Math.max(.1, e.act.at.swing - .1); }
}, { turns: true });
/** keeps his guard up */
export const guard = (e, dt) => { near(e, 1.75, dt); e.cd = 1; if (!(e.broken > 0) && !(e.open > 0)) { e.setBlock(true); e.blockT = 1; } };
/** stands there, sword in hand */
export const stand = (e, dt) => { near(e, 2.1, dt); };
/** between two touches: both take their distance again, he walks backwards and keeps his eyes on the hero */
export const apart = to => (e, dt) => { const P = e.C.P, d = flatDist(e.pos, P.pos); e.wantYaw = yawTo(e.pos, P.pos); if (d < 2.9) { flatDist(to, P.pos) > 2.9 && flatDist(e.pos, to) > .4 ? e.walkTo(to, 1.9, .3) : e.walkAway(P.pos, 1.9); } e.wantYaw = yawTo(e.pos, P.pos); };
