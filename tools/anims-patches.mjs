// Patches found by the gesture team for files it does not own. Tried in the running game with tools/anims-lab.mjs (PATCH=1); written into the files only by their owners or by the integrator: node tools/anims-lab.mjs apply
// Everything they call lives in src/life/hand.js. imports: a line of imports, which vite rewrites: in the served file the new import is put before the first statement.
const ahead = (names, from = '/src/life/hand.js') => t => `import { ${names} } from '${from}';\n` + t;
export const PATCHES = [
  { file: 'src/life/people-kit.js', why: "the joined body remembers its parts", find: String.raw`for (const m of K.parts[n + LODS[lod]] ?? []) L.push(m); let nv`,
    put: String.raw`for (const m of K.parts[n + LODS[lod]] ?? []) { m.userData.part = n; L.push(m); } let nv` },
  { file: 'src/life/people-kit.js', why: "same", find: String.raw`let at = 0, k = 0; const groups = [];`,
    put: String.raw`let at = 0, k = 0; const groups = [], seq = [];` },
  { file: 'src/life/people-kit.js', why: "same", find: String.raw`if (skin !== null && isSkin !== skin) continue; const A = m.geometry.attributes`,
    put: String.raw`if (skin !== null && isSkin !== skin) continue; seq.push(m); const A = m.geometry.attributes` },
  { file: 'src/life/people-kit.js', why: "same", find: String.raw`K.cache.set(id, g); return g;`,
    put: String.raw`g.userData.seq = seq; K.cache.set(id, g); return g;` },
  { file: 'src/life/people-kit.js', why: "hats and shoes can be taken off: another list of triangles, same vertices", find: String.raw`const me = L[l] = new THREE.SkinnedMesh(g, l ? mats[0] : mats);`,
    put: String.raw`const me = L[l] = new THREE.SkinnedMesh(act.worn ? bare(g, g.userData.seq, act.worn) : g, l ? mats[0] : mats); me.userData.full = g;` },
  { file: 'src/life/people-kit.js', why: "same", find: String.raw`/** gives the memory of a detailed body back */`,
    put: String.raw`/** { hat, shoes }: false takes them off */
    wear(w) { if (act.worn && act.worn.hat === w.hat && act.worn.shoes === w.shoes) return; act.worn = w; for (const q of L) if (q) q.geometry = bare(q.userData.full, q.userData.full.userData.seq, w); act.beat++; },
    /** gives the memory of a detailed body back */` },
  { file: 'src/life/people-kit.js', why: "same", find: String.raw`q.removeFromParent(); q.geometry.dispose(); K.cache.delete`,
    put: String.raw`q.removeFromParent(); forget(q.userData.full); K.cache.delete` },
  { file: 'src/life/person.js', why: "quilt laid on the body, things in the hands", find: String.raw`import { quilt, sledge } from './things.js';`,
    put: String.raw`import { sledge } from './things.js';
import { HELD, heldBy, late, stage, stance, manners, quilt } from './hand.js';`, imports: true, served: t => ahead('HELD, heldBy, late, stage, stance, manners, quilt')(t.replace(/import \{ quilt, sledge \}/, 'import { sledge }')) },
  { file: 'src/life/person.js', why: "sewing, chopping, stirring, pouring and carving have their tool", find: String.raw`const PROP = { eat_bowl:`,
    put: String.raw`const PROP = { ...HELD, eat_bowl:` },
  { file: 'src/life/person.js', why: "a step before the high vats, away from the staves", find: String.raw`to = V(s.pos.x, y, s.pos.z); if (post === 'lie')`,
    put: String.raw`to = stance(s, c, V(s.pos.x, y, s.pos.z)); if (post === 'lie')` },
  { file: 'src/life/person.js', why: "the block goes with the woodcutter", find: String.raw`uncover() { this.cover?.removeFromParent(); this.cover = null; }`,
    put: String.raw`uncover() { if (this.cover) { this.cover.removeFromParent(); this.cover = null; } if (!this.on) stage(this, false); }` },
  { file: 'src/life/person.js', why: "no hat in bed or on a guest, no sandals on the boards", find: String.raw`const a = this.actor; if (!a) return; if (t === undefined) { const c = this.clip`,
    put: String.raw`const a = this.actor; if (!a) return; a.wear(manners(this)); if (t === undefined) { const c = this.clip` },
  { file: 'src/life/person.js', why: "same as PROP", find: String.raw`this.things = PROP[c].map(`,
    put: String.raw`this.things = (HELD[c] ? heldBy(this, c) : PROP[c]).map(` },
  { file: 'src/life/person.js', why: "socks touch the mat", find: String.raw`a.root.position.copy(this.pos); a.root.rotation.y = w.yaw;`,
    put: String.raw`a.root.position.copy(this.pos); if (a.worn && !a.worn.shoes) a.root.position.y -= .018 * s; a.root.rotation.y = w.yaw;` },
  { file: 'src/life/person.js', why: "bowls level between the palms, thread, chopping block", find: String.raw`a.flush(); if (this.asleep`,
    put: String.raw`a.flush(); if (this.things) late(this.things, a); stage(this); if (this.asleep` },
  { file: 'src/life/life.js', why: "tools of the hands", find: String.raw`import { bokken, hole, shovel, ladder } from './things.js';`,
    put: String.raw`import { bokken, hole, shovel, ladder } from './things.js';
import { tool, fit } from './hand.js';`, imports: true, served: t => ahead('tool, fit')(t) },
  { file: 'src/life/life.js', why: "same", find: String.raw`if (g === undefined) { g = this.propSrc?.getObjectByName(name) ?? null;`,
    put: String.raw`if (g === undefined && (g = tool(name) ?? undefined)) this.propLib.set(name, g); if (g === undefined) { g = this.propSrc?.getObjectByName(name) ?? null;` },
  { file: 'src/life/life.js', why: "the bowl stands on the palm", find: String.raw`if (!g || !bone) return null; const o = g.clone();`,
    put: String.raw`if (!g || !bone) return null; const o = left ? fit(g.clone(), name) : g.clone();` },
  { file: 'src/life/places.js', why: "a bed keeps 1 x 2 m", find: String.raw`import { V, flat, yawTo, stand, open } from './walk.js';`,
    put: String.raw`import { V, flat, yawTo, stand, open } from './walk.js';
import { onBed } from './hand.js';`, imports: true, served: t => ahead('onBed')(t) },
  { file: 'src/life/places.js', why: "nobody works where somebody sleeps", find: String.raw`free(o, who) { if (this.bad.has(this.key(o))) return false;`,
    put: String.raw`beds = new Map();
  free(o, who) { if (this.bad.has(this.key(o))) return false; if (this.beds.size && o.kind !== 'bed' && !/^anchor_bed/.test(o.name ?? '')) for (const [n, b] of this.beds) if (n !== who && onBed(b, o)) return false;` },
  { file: 'src/life/places.js', why: "who sat there finds another place", find: String.raw`this.held.set(this.key(o), who); who.held = this.key(o); return o; }`,
    put: String.raw`this.held.set(this.key(o), who); who.held = this.key(o); if (o.kind === 'bed') { this.beds.set(who, o); for (const n of this.L.npcs) if (n !== who && n.row && n.spot && n.spot.kind !== 'bed' && !n.tour && onBed(o, n.spot)) n.go(this.spot(n, n.row[2], n.row[3], n.row[4]), !n.seen); } return o; }` },
  { file: 'src/life/places.js', why: "same", find: String.raw`leave(who) { if (who.held`,
    put: String.raw`leave(who) { this.beds.delete(who); if (who.held` },
  { file: 'src/life/people-kit.js', why: "hats and shoes", find: String.raw`import { Animator } from '../player/animator.js';`,
    put: String.raw`import { Animator } from '../player/animator.js';
import { bare, forget } from './hand.js';`, imports: true, served: t => ahead('bare, forget')(t) },
];
