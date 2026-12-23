// The living village (G.life): villagers, cats, and the ambient life of ambient.js.
//  life.npcs           [{ pos, yaw, eye, label, kind, role, inside, state }]        life.cats  [{ pos, yaw, state }]
//  life.interactables  [{ pos, label, verb, reach, enabled, run(player) }] read by src/ui/interact.js
//  events sent         talk{npc,text}, pet{cat}, meow{cat,pos}, step{...who}, door{door,open}
import * as THREE from 'three';
import { Villager } from './villagers.js';
import { Cat } from './cats.js';
import { V, flat, yawTo } from './walk.js';
const qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), va = V(), vb = V(), X = V(1, 0, 0), Y = V(0, 1, 0);
const CATS = 9, APART = 26;

class Life {
  constructor(G) { this.G = G; this.npcs = []; this.cats = []; this.interactables = []; this.seats = new Set(); this.ambient = null; }
  async init() {
    const G = this.G, W = G.world, L = W.layout, list = (L.cats ?? []).map((c, i) => { const y = c.y ?? W.height(c.x, c.z); return { pos: V(c.x, y, c.z), yaw: W.anchors.find(a => a.name.startsWith('anchor_cat') && flat(a.pos, c) < .5)?.ry ?? c.yaw ?? 0, coat: [0, 0, 1][i % 3], indoor: !!W.roomAt(V(c.x, y + .4, c.z)) }; });
    for (const a of W.anchors) if (a.name.startsWith('anchor_cat') && list.length < CATS && !list.some(c => flat(c.pos, a.pos) < APART)) list.push({ pos: a.pos.clone(), yaw: a.ry, coat: [2, 1, 2, 0][list.length % 4], indoor: !!W.roomAt(V(a.pos.x, a.pos.y + .4, a.pos.z)) });
    const safe = p => p.catch(e => (console.warn('[life]', e), null)); this.npcs = (await Promise.all((L.npcs ?? []).map((s, i) => safe(new Villager(this, s, i).init())))).filter(Boolean); this.cats = (await Promise.all(list.map((s, i) => safe(new Cat(this, s, i).init())))).filter(c => c && !c.missing);
    this.interactables = [...this.npcs, ...this.cats].map(o => o.target); try { const m = await import('./ambient.js'); this.ambient = await m.create(G); } catch (e) { console.warn('[life] no ambient life', e); }
    const E = G.events, scare = d => { for (const c of this.cats) if (c.far < 9) c.flee(d.pos ?? G.player.pos); }; E.on('swing', scare); E.on('draw', scare); E.on('bell', d => { for (const c of this.cats) if (c.pos.distanceTo(d.pos) < 14) c.flee(d.pos); });
    E.on('lamp', ({ lamp, on }) => { if (on || !lamp.fire) return; const n = this.npcs.find(n => n.role === 'warm_hands' && n.state === 'work' && flat(n.pos, lamp.pos) < 3.5); if (!n || n.relight) return; n.relight = { lamp, t: 7 }; if (n.far < 9) n.say(n.voice.draw('fire')); });
    return this;
  }
  /** broom held upright beside the body (k = 1) or as the clip holds it for sweeping (k = 0) */
  carryPose(b, actor, k) {
    if (k < .01) { b.quaternion.identity(); b.position.set(0, 0, 0); return; } const s = b.parent; if (!s) return; s.getWorldQuaternion(qa).invert(); actor.root.getWorldQuaternion(qb); va.set(-.10, -1, .16).normalize().applyQuaternion(qb).applyQuaternion(qa); qb.setFromUnitVectors(vb.set(0, -1, 0), va); b.quaternion.identity().slerp(qb, k); b.position.set(0, 0, 0).addScaledVector(va, -.62 * k);
  }
  update(dt) {
    for (const n of this.npcs) { n.update(dt); const r = n.relight; if (r && (r.t -= dt) <= 0) { if (!r.lamp.on) this.G.world.setLamp(r.lamp, true); n.relight = null; } }
    for (const c of this.cats) c.update(dt); this.ambient?.update?.(dt);
    if ((this.fog = (this.fog ?? 1) - dt) < 0) { this.fog = 1.6 + Math.random(); const cold = this.G.player; for (const n of this.npcs) if (n.far < 12 && !n.inside && n.actor.bones.head) { n.actor.bones.head.getWorldPosition(va); va.y += .07; const f = V(Math.sin(n.yaw), 0, Math.cos(n.yaw)); this.ambient?.puff?.(va.clone().addScaledVector(f, .20), f, .35); } }
  }
}
export const create = G => new Life(G).init();
