// Where people do things: the anchors of the houses and landmarks, and free spots in the squares, streets and fields. Every spot is held by one person at a time.
// spot: { pos, ry, near (where one stands before taking it), house (null outside), low: seated on an anchor, ring, key }
import { PLACES } from './households.js';
import { V, flat, yawTo, stand, open } from './walk.js';
import { onBed } from './hand.js';
/** open places: centre, radius; fire: people stand round it; face: they look at this point; line: they keep to the paths */
const AREAS = { square: [1, 49.5, 9], street_low: [0, 70, 8, { long: 12 }], street_mid: [0, 91, 8, { long: 10 }], gate: [-1.5, 100, 5], street_high: [0, 121, 7, { long: 13 }], street_all: [0, 92, 8, { long: 44 }], terrace: [0, 172, 9], well: [-14.5, 98, 4.2, { face: 1, ring: 1.25 }], lane: [29, 93, 7], garden: [94, 78, 12], forest: [-88, 50, 10], bamboo: [-90, 108, 10],
  farm_yard: [-62, 147, 8], dojo_yard: [55, 116, 7], lake_shore: [-14, 40, 6], shore: [-16, 36, 6, { face: [-16, 0] }], stall: [12.6, 46.6, 4.5, { face: [15, 46.6] }], fire: [-8.2, 47.2, 3.4, { face: 1, ring: 1.75, fire: true }], pier: [62, -62, 9], cemetery: [-98, 233, 9], torii: [128, -122, 9], shrine: [-90, 45, 7, { face: [-95, 45] }], hamlet_sq: [296, 93, 9], castle_court: [-301, 73.6, 4.6], castle_gate: [-270, 121, 6], castle_road: [-292, 108, 22],
  pass: [258, 247, 9], upper: [44, -326, 9, { face: [44, -340] }], bath: [196, -247, 9], lookout: [290, -118, 3.5, { face: [0, 0] }], cave: [299, -26.5, 4, { face: [303, -27] }], marsh: [184, -26, 14], terraces: [250, 106, 16], hens: [292.4, 96.4, 2.6, { face: [292, 94] }], wood_yard: [310.5, 87.4, 3, { face: [313, 86] }], stable: [-314, 107.5, 5], castle_yard: [-298, 114, 10], cart_a: [276, 96, 5], cart_b: [8, 56, 5], charcoal_yard: [-236, -73, 9], charcoal: [-243, -75, 7], camp: [-110, -101.6, 5, { fire: true }] };
/** the houses that belong to a place of the list, by asset; the others are the closest object with a room */
const HOMES = { shrine: [['minka_a', 80]], castle: [['castle_keep_a', 60], ['guard_hut_a', 60]], hamlet: [['gassho_a', 40], ['gassho_b', 20]], onsen: [['bathhouse_a', 30]], mill: [['watermill_a', 20]], checkpoint: [['guard_hut_a', 25]], landing: [['fisher_hut_a', 20]], charcoal: [['charcoal_hut_a', 20]], pagoda: [['hall_a', 12]], dojo: [['dojo_a', 30], ['minka_a', 8]] };
/** things outside that carry anchors of their own */
const LOOSE = { bath: ['onsen_pool_a', 'onsen_pool_b'], pier: ['jetty_a'], upper: ['jetty_a'], pass: ['checkpoint_gate_a', 'guard_hut_a'], castle_gate: ['castle_gate_a'], castle_court: ['castle_keep_a'], charcoal_yard: ['charcoal_kiln_a'], lookout: ['lookout_a'], cave: ['altar_cave_a'], square: ['bench_a'], street_low: ['bench_a'], fire: ['bench_a'], hamlet_sq: ['bench_a'], onsen: ['onsen_pool_a', 'onsen_pool_b'], mill: ['watermill_a'], landing: ['jetty_a'], castle_yard: ['bench_a'], checkpoint: ['checkpoint_gate_a'], castle: ['castle_gate_a'] };

export class House {
  constructor(P, obj) {
    const W = P.W; Object.assign(this, { W, obj, rooms: W.rooms.filter(r => r.obj === obj), anchors: W.anchors.filter(a => a.obj === obj && /^anchor_(sit|work|bed|cook|pray|play|stand|pet)/.test(a.name)), lamps: W.lamps.filter(l => l.obj === obj && W.roomAt(l.pos)?.obj === obj), people: new Set(), dressed: null });
    if (obj.name === 'dojo_a' && !this.anchors.some(a => /^anchor_bed/.test(a.name))) for (const [i, [x, z]] of [[6.5, -1.4], [6.5, .7], [6.5, 2.8], [-6.5, 3.6]].entries()) this.anchors.push({ name: 'anchor_bed_' + (i + 1), obj, pos: V(x, .78, z).applyMatrix4(obj.matrix), ry: obj.ry, half: V(1, 1, 1), extras: { use: 'futon' } });   // the dojo has no beds of its own
    this.pos = obj.pos; this.entry = this.findEntry();
  }
  /** the door one uses: { door, inn, out, yaw (outwards) }; a house without a leaf is entered through its widest opening */
  findEntry() {
    const { W, obj } = this; let best = null; const floor = p => { const g = W.col.ground(p.x, p.y, p.z, .5, 2.6); if (g) p.y = g.point.y; return p; };
    for (const d of obj.doors) { const c = d.center; for (const [x, z] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = Math.cos(obj.ry), s = Math.sin(obj.ry), n = V(k * x + s * z, 0, -s * x + k * z), at = l => V(c.x + n.x * l, c.y, c.z + n.z * l), i = at(-1), o = at(1.45); if (!W.roomAt(i) || W.roomAt(o)) continue; floor(i); floor(o); const up = o.y - W.height(o.x, o.z); if (up > 1.9) continue; const sc = (stand(W, o.x, o.z, o.y) === null ? 6 : 0) + Math.max(0, up) + (/door_2|door_3/.test(d.name) ? 1 : 0); if (!best || sc < best.sc) best = { sc, door: d, inn: i, out: o, yaw: Math.atan2(n.x, n.z) }; } }
    if (!best) { const r = this.rooms[0]; if (!r) return null; for (let k = 0; k < 24; k++) { const a = k / 24 * 6.2832, dir = V(Math.sin(a), 0, Math.cos(a)), o = V(r.center.x, r.center.y - r.half.y + 1.1, r.center.z), h = W.col.raycast(o, dir, 9, { terrain: false }), l = h?.distance ?? 9; const c = Math.cos(r.ry), s = Math.sin(r.ry), e = Math.min(r.half.x / Math.max(.05, Math.abs(c * dir.x - s * dir.z)), r.half.z / Math.max(.05, Math.abs(s * dir.x + c * dir.z))); if (l < e + 1.4) continue; const at = q => floor(V(o.x + dir.x * q, o.y, o.z + dir.z * q)), sc = 5 - l * .2; if (!best || sc < best.sc) best = { sc, door: null, inn: at(e - .8), out: at(e + 1.3), yaw: a }; } }
    return best;
  }
  /** its furniture is on screen, or the house is open enough to be looked into */
  get shown() { this.dressed ??= this.W.interiors.list.find(i => i.obj === this.obj) ?? false; return this.dressed ? this.dressed.group.visible : true; }
  get closed() { return !!this.dressed; }
}

export class Places {
  constructor(L) { this.L = L; this.W = L.G.world; this.houses = new Map(); this.byObj = new Map(); this.slots = new Map(); this.held = new Map(); }
  house(obj) { let h = this.byObj.get(obj); if (!h) this.byObj.set(obj, h = new House(this, obj)); return h; }
  /** houses of a place, the main one first */
  homes(id) {
    let l = this.houses.get(id); if (l) return l; l = []; const p = PLACES[id], W = this.W, c = AREAS[id], at = p ? { x: p.pos[0], z: p.pos[1] } : c && { x: c[0], z: c[1] };
    if (HOMES[id] && at) for (const [a, r] of HOMES[id]) l.push(...W.objects.filter(o => o.name === a && flat(o.pos, at) < r).sort((q, s) => flat(q.pos, at) - flat(s.pos, at)));
    if (!l.length && p?.asset && !/tent|shrine/.test(p.asset)) { const o = W.objects.filter(o => o.name === p.asset).sort((q, s) => flat(q.pos, at) - flat(s.pos, at))[0]; if (o && flat(o.pos, at) < 8) l.push(o); }
    l = l.map(o => this.house(o)).filter(h => h.entry && h.rooms.length); this.houses.set(id, l); return l;
  }
  area(id) { if (AREAS[id]) return AREAS[id]; const p = PLACES[id]; return p ? [p.pos[0], p.pos[1], 7] : null; }
  key(o) { return o.key ??= `${o.pos.x.toFixed(1)},${o.pos.y.toFixed(1)},${o.pos.z.toFixed(1)}`; }
  /** places that could not be reached: nobody is sent there again */
  bad = new Set();
  beds = new Map();
  free(o, who) { if (this.bad.has(this.key(o))) return false; if (this.beds.size && o.kind !== 'bed' && !/^anchor_bed/.test(o.name ?? '')) for (const [n, b] of this.beds) if (n !== who && onBed(b, o)) return false; const h = this.held.get(this.key(o)), P = this.L.G.player; return (!h || h === who) && !(P?.seat && flat(P.pos, o.pos) < .7); }
  take(o, who) { this.leave(who); this.held.set(this.key(o), who); who.held = this.key(o); if (o.kind === 'bed') { this.beds.set(who, o); for (const n of this.L.npcs) if (n !== who && n.row && n.spot && n.spot.kind !== 'bed' && !n.tour && onBed(o, n.spot)) n.go(this.spot(n, n.row[2], n.row[3], n.row[4]), !n.seen); } return o; }
  leave(who) { this.beds.delete(who); if (who.held && this.held.get(who.held) === who) this.held.delete(who.held); who.held = null; }
  /** the open slots of an area, made once: pairs that face each other, and the ring round a fire */
  open(id) {
    let l = this.slots.get(id); if (l) return l; l = []; const a = this.area(id), W = this.W; if (!a) return l; const [cx, cz, r, o = {}] = a, y0 = this.floor(cx, cz), ok = (x, z, y = this.floor(x, z)) => y === null ? null : stand(W, x, z, y, .32, 1.5, .4), f = o.face === 1 ? { x: cx, z: cz } : o.face ? { x: o.face[0], z: o.face[1] } : null;
    if (o.ring) { const n = o.fire ? 9 : 5; for (let i = 0; i < n; i++) for (const d of [0, .35, .7]) { const t = i / n * 6.2832 + .4, x = cx + Math.sin(t) * (o.ring + d), z = cz + Math.cos(t) * (o.ring + d), y = ok(x, z); if (y === null || W.roomAt(V(x, y + 1, z))) continue; l.push({ pos: V(x, y, z), ry: yawTo({ x, z }, f), ring: true }); break; } }
    let s = 1; for (const c of id) s = (s * 31 + c.charCodeAt(0)) % 9973; const rnd = () => (s = (s * 16807 + 11) % 2147483647) / 2147483647; const taken = l.map(q => q.pos), far = (x, z, d) => taken.every(q => Math.hypot(q.x - x, q.z - z) > d);
    for (let k = 0; k < 260 && l.length < (r > 20 ? 40 : 26); k++) {
      const t = rnd() * 6.2832, d = Math.sqrt(rnd()) * r, x = cx + Math.sin(t) * d, z = cz + Math.cos(t) * d * (o.long ? o.long / r : 1); if (!far(x, z, 1.9)) continue; const y = ok(x, z); if (y === null || W.roomAt(V(x, y + 1, z)) || W.col.normal(x, z).y < .9 || !this.roomy(x, y, z) || !this.airy(x, y, z)) continue; const mid = W.sample(x, z, 1); if (mid > .8 && rnd() < .6) continue;
      const g = f ? yawTo({ x, z }, f) : rnd() * 6.2832, x2 = x + Math.sin(g) * .98, z2 = z + Math.cos(g) * .98, y2 = f ? null : ok(x2, z2), A = { pos: V(x, y, z), ry: g }; taken.push(A.pos); l.push(A); if (y2 !== null && Math.abs(y2 - y) < .22 && far(x2, z2, .9)) { const B = { pos: V(x2, y2, z2), ry: g + Math.PI, pair: A }; A.pair = B; taken.push(B.pos); l.push(B); }
    }
    for (const q of l) { q.area = id; q.near = q.pos; q.house = null; } this.slots.set(id, l); return l;
  }
  /** room enough around: not wedged between a wall and a barrel */
  roomy(x, y, z) { let n = 0; for (let k = 0; k < 8; k++) { const a = k * .7854; if (stand(this.W, x + Math.sin(a) * .7, z + Math.cos(a) * .7, y, .25, 1.4, .45) !== null) n++; } return n >= 6; }
  /** at least two ways lead out of here: not a pocket behind a sledge */
  airy(x, y, z) { let n = 0; for (let k = 0; k < 8 && n < 2; k++) { const a = k * .7854; if (open(this.W, { x, y, z }, x + Math.sin(a) * 2.4, z + Math.cos(a) * 2.4, .24, 1.4) !== null) n++; } return n > 1; }
  /** the ground one walks on: the terrain, or a bridge or a deck above water */
  floor(x, z) { const W = this.W, h = W.height(x, z), wet = Math.max(W.water, W.wetAt?.(x, z) ?? -99); if (h > wet + .1) { const g = W.col.ground(x, h, z, .7, .3); return g?.normal.y > .6 ? g.point.y : h; } const g = W.col.ground(x, wet, z, 2.6, 1); return g && g.point.y > wet + .1 ? g.point.y : null; }
  /** a place to stand next to an anchor */
  beside(a, inside) { if (a.beside !== undefined) return a.beside; const W = this.W, y = a.pos.y; let b = null, C = inside ? W.roomAt(V(a.pos.x, y + .6, a.pos.z))?.center : null; const free = (x, q, z) => { const d = Math.hypot(C.x - x, C.z - z); return d < 1 || open(W, { x, y: q, z }, x + (C.x - x) / d * .8, z + (C.z - z) / d * .8, .2, 1.3) !== null; }; if (/bath/.test(a.extras?.use ?? '') && !inside) { // out of the water: the edge of the pool
      for (let r = .8; r < 4 && !b; r += .3) for (let k = 0; k < 14 && !b; k++) { const t = a.ry + Math.PI + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * .449, x = a.pos.x + Math.sin(t) * r, z = a.pos.z + Math.cos(t) * r, h = W.height(x, z), g = W.col.ground(x, h + .4, z, .5, 1.2), q = g && g.point.y > y + .45 ? stand(W, x, z, g.point.y, .24, 1.4, .4) : null; if (q !== null && this.airy(x, q, z)) b = V(x, q, z); } if (b) return a.beside = b; }
    for (const r of [...(C ? [0, .3, .5, .7, .9, 1.15, 1.4, C] : []), 0, .3, .5, .7, .9, 1.15, 1.4]) { if (r === C) { C = null; continue; } for (let k = 0; k < (r ? 10 : 1); k++) { const t = a.ry + k * .628, x = a.pos.x + Math.sin(t) * r, z = a.pos.z + Math.cos(t) * r, q = stand(W, x, z, y + .1, .2, 1.3, .55); if (q === null || (inside ? !W.roomAt(V(x, q + .8, z)) : Math.abs(W.height(x, z) - a.pos.y) < 1.6 && q > W.height(x, z) + .28 || !this.airy(x, q, z)) || (C && !free(x, q, z))) continue; b = V(x, q, z); break; } if (b) break; } return a.beside = b; }
  /** an anchor of a house may be out of doors: the yard, the wheel, the pool */
  under(a, house) { return a.under ??= !/^anchor_(stand|sit|pray|pet)/.test(a.name) || this.W.roomAt(V(a.pos.x, a.pos.y + .8, a.pos.z))?.obj === house.obj || !this.airy(a.pos.x, a.pos.y, a.pos.z); }
  fromAnchor(a, house, who) { const near = this.beside(a, !!house && this.under(a, house)), k = a.name.slice(7).split(/[_:]/)[0].replace(/\d+$/, ''); return this.take({ pos: a.pos, ry: a.ry, near: near ?? a.pos.clone(), house: house && !this.under(a, house) ? null : house, kind: k, low: /sit|bed/.test(k), anchor: a, use: a.extras?.use ?? '' }, who); }
  /**
   * the spot for a row of the day. use: 'kind:use' of an anchor, 'stand', 'stand:porch', 'mat' (on the ground), 'fire'. Falls back on something close to it, never on nothing
   */
  spot(who, id, use = 'stand', clip = '') {
    const [k, u = ''] = use.split(':'); if (k === 'roof') return this.roof(who) ?? this.outside('hamlet_sq', who, clip); if (k === 'at') { const [x, z, ry] = u.split(',').map(Number), y = this.floor(x, z); return this.take({ pos: V(x, y, z), near: V(x, y, z), ry, house: null }, who); } if (use === 'stand:porch') return this.porch(id, who); if (k === 'fire') return this.spot(who, id === 'pass' ? 'pass_fire' : 'fire', 'stand', clip);
    const inHouse = this.homes(id), loose = LOOSE[id], W = this.W;
    if (k !== 'mat' && (inHouse.length || loose || AREAS[id]) && !(k === 'stand' && !u) && k !== 'round' && k !== 'haul' && k !== 'walk' && k !== 'lights') {
      const kind = a => a.name.startsWith('anchor_' + k), find = (l, f, h) => { const c = l.filter(a => f(a) && this.free(a, who)); if (!c.length) return null; const n = who.i % c.length; const g = c[u === 'futon' || u === 'nap' ? n : 0]; return this.fromAnchor(g, h ?? inHouse.find(q => q.obj === g.obj) ?? null, who); };
      // the same family keeps to the same house of a hamlet
      const mine = inHouse.length > 1 ? [...inHouse.slice(who.hearth % inHouse.length), ...inHouse.slice(0, who.hearth % inHouse.length)] : inHouse; let s = null;
      if (loose) { const c = AREAS[id] ?? this.area(id), objs = W.anchors.filter(a => loose.includes(a.obj.name) && Math.hypot(a.pos.x - c[0], a.pos.z - c[1]) < 26); s = find(objs, a => kind(a) && (a.extras?.use ?? '') === u, null) ?? (u === 'bench' ? find(objs, a => kind(a), null) : null); }
      for (const h of mine) { if (s) break; s = find(h.anchors, a => kind(a) && (a.extras?.use ?? '') === u, h); }
      for (const h of mine) { if (s) break; s = find(h.anchors, a => kind(a), h) ?? (k === 'bed' ? null : find(h.anchors, a => a.name.startsWith('anchor_sit'), h)); if (s) s.other = true; }
      for (const h of mine) { if (s) break; s = this.inRoom(h, who); if (s) s.other = true; }
      if (s) return s;
    }
    if (inHouse.length && !AREAS[id]) { if (k === 'mat' || k === 'walk') return this.inRoom(inHouse[0], who); if (k === 'stand') return this.porch(id, who); }
    return this.outside(id, who, clip);
  }
  outside(id, who, clip = '') {
    const a = id === 'pass_fire' ? 'pass' : AREAS[id] ? id : PLACES[id]?.region && AREAS[id] ? id : id, l = this.open(a).filter(q => this.free(q, who)); if (!l.length) { const c = this.area(a) ?? [0, 49, 8], y = this.floor(c[0], c[1]) ?? this.W.height(c[0], c[1]); return { pos: V(c[0], y, c[1]), near: V(c[0], y, c[1]), ry: who.i, house: null, area: a }; }
    if (id === 'pass_fire') l.sort((p, q) => flat(p.pos, { x: 256, z: 246 }) - flat(q.pos, { x: 256, z: 246 })); let s = null; const ring = l.filter(q => q.ring); if (ring.length && /warm|well|sit|shamisen|biwa|clap|joy/.test(clip)) s = ring[(who.i * 7) % ring.length];
    if (!s && /talk|laugh/.test(clip)) { s = l.find(q => q.pair && !this.free(q.pair, who) && this.held.get(this.key(q.pair))?.row?.[4]?.match(/talk|laugh/)); s ??= l.filter(q => q.pair && this.free(q.pair, who))[who.i % 5]; }
    s ??= id === 'pass_fire' ? l[0] : l[(who.i * 5 + (who.rowN ?? 0) * 3) % l.length]; return this.take(s, who);
  }
  /** beside the road at a point of a tour, out of the way of those who pass */
  wayside(p, who) { const f = this.W.col.ground(p.x, p.y, p.z, 1, 1.2)?.point.y ?? p.y; for (let k = 0; k < 14; k++) { const a = (who.i * 5 + k * 3) * .4488, r = k < 12 ? 1.3 + (k % 3) * .35 : 0, x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r, y = stand(this.W, x, z, f, .27, 1.45, .5); if (y === null || Math.abs(y - f) > .5 || (r && !this.roomy(x, y, z))) continue; return this.take({ pos: V(x, y, z), near: V(x, y, z), ry: a + Math.PI, house: null }, who); } return { pos: V(p.x, f, p.z), near: V(p.x, f, p.z), ry: who.i, house: null }; }
  /** on the porch roof of the first house of the hamlet: 2.9 m up, over the square */
  roof(who) { this.ledge ??= [299.9, 303.6].map(x => { const W = this.W, g = W.col.ground(x, 29.2, 95.15, .4, 2.8), y0 = this.floor(x, 93); return g && y0 !== null && g.point.y > y0 + 2 && g.point.y < y0 + 4 ? { pos: V(x, g.point.y, 95.15), near: V(x, y0, 93.05), ry: Math.PI, house: null, climb: true, lip: V(x, g.point.y, 94.3) } : null; }).filter(Boolean); const s = this.ledge.find(q => this.free(q, who)); return s ? this.take(s, who) : null; }
  /** in front of a house, beside its door, back to the wall */
  porch(id, who) {
    const h = this.homes(id)[who.hearth % (this.homes(id).length || 1)]; if (!h) return this.outside(id, who); h.porch ??= (() => { const e = h.entry, out = []; for (const f of [.5, 1.1, 1.9]) for (const s of [-1.5, 1.5, -2.5, 2.5, 0]) { const x = e.out.x + Math.cos(e.yaw) * s + Math.sin(e.yaw) * f, z = e.out.z - Math.sin(e.yaw) * s + Math.cos(e.yaw) * f, y = this.floor(x, z), q = y === null ? null : stand(this.W, x, z, y, .3, 1.5, .6); if (q === null || Math.abs(q - e.out.y) > 1.3 || this.W.roomAt(V(x, q + 1, z)) || !this.roomy(x, q, z) || out.some(p => flat(p.pos, { x, z }) < 1.4)) continue; out.push({ pos: V(x, q, z), ry: e.yaw + s * .12, porch: true }); } for (const q of out) { q.near = q.pos; q.house = null; } return out; })();
    const s = h.porch.find(q => this.free(q, who)); return s ? this.take(s, who) : this.outside(PLACES[id]?.region ? id : 'street_mid', who);
  }
  /** somewhere on the floor of a room */
  inRoom(h, who) { h.floor ??= (() => { const out = [], r = h.rooms[0]; for (let k = 0; k < 90 && out.length < 6; k++) { const a = k * 2.4, d = Math.sqrt(k / 90), c = Math.cos(r.ry), s = Math.sin(r.ry), lx = Math.sin(a) * d * (r.half.x - .6), lz = Math.cos(a) * d * (r.half.z - .6), x = r.center.x + c * lx + s * lz, z = r.center.z - s * lx + c * lz, y = stand(this.W, x, z, r.center.y - r.half.y + .35, .26, 1.4, .6); if (y === null || out.some(p => flat(p.pos, { x, z }) < 1)) continue; out.push({ pos: V(x, y, z), ry: k, house: h, near: V(x, y, z), floor: true }); } return out; })(); const s = h.floor.find(q => this.free(q, who)); return s ? this.take(s, who) : null; }
}
