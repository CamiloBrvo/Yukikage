// The living background: wind, snow, water, forest, village and houses, crossfaded by place, weather and hour, plus rare sounds thrown here and there.
import { Loop } from './mixer.js';
import { rainSound } from '../render/rain.js';
/** puts the generated rain in the mixer under the names a file would have */
function makeRain(M) { if (M.rainMade || !M.ctx || !M.meta?.loops) return !!M.rainMade; M.rainMade = true; const s = rainSound(); for (const k of ['rain', 'roof']) { const { data, rate, seconds } = s[k], b = M.ctx.createBuffer(2, data[0].length, rate); data.forEach((d, c) => b.copyToChannel(d, c)); M.meta.loops[k] = { pad: 0, s: seconds, g: k === 'rain' ? .34 : .42 }; M.buffers[`loop_${k}.m4a`] = Promise.resolve(b); } return true; }
const R = (a, b) => a + Math.random() * (b - a), clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, dist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), HOUSE = /^(machiya|minka|teahouse)/;

export class Ambience {
  constructor(G, M) {
    this.G = G; this.M = M; this.t = 0; this.acc = 0; this.gustT = 0; this.gust = .5; this.gustTo = .5; this.purrT = 0; this.next = {}; const L = (n, o) => new Loop(M, n, o);
    this.over = null; G.events.on('rainOn', e => { this.over = e.surface; }); G.events.on('drip', e => { if (Math.random() < .7) M.play('koi', { pos: e.pos, gain: .16, rate: 1.7, vary: .25 }); }); G.events.on('gust', e => { this.gustTo = Math.max(this.gustTo, e.k); this.gustT = 2.5; });
    this.L = { rain: L('rain', { wide: true }), roof: L('roof', { wide: true, bus: 'inside' }), roofOut: L('roof', { wide: true }), wind: L('wind', { wide: true }), gust: L('gust', { wide: true }), hush: L('hush', { wide: true }), forest: L('forest', { wide: true }), whistle: L('whistle', { wide: true, bus: 'inside' }), whistleOut: L('whistle', { wide: true }), lake: L('lake', { ref: 5 }), brook: L('brook', { ref: 2.2 }), murmur: L('murmur', { ref: 5 }), fireA: L('fire', { ref: 1.8 }), fireB: L('fire', { ref: 1.8 }), kettle: L('kettle', { ref: 1.4 }), purr: L('purr', { ref: .8 }) };
  }
  world() { const W = this.G.world, by = re => W.objects.filter(o => re.test(o.name)); this.places = { houses: by(HOUSE), bamboo: by(/^bamboo/), trees: by(/^(cedar|pine)/), koi: by(/^bridge_koi/)[0], tea: by(/^teahouse/)[0], bell: by(/^belltower/)[0] }; }
  /** fires at random intervals while cond is true */
  every(name, dt, cond, a, b, fn) { let n = this.next[name] ??= R(a, b) * .6; if (!cond) return; if ((n -= dt) <= 0) { n = R(a, b); fn(); } this.next[name] = n; }
  near(list, p, r) { let best = null, n = 0; for (let i = 0; i < 60 && list.length; i++) { const o = list[Math.random() * list.length | 0]; if (dist(o.pos, p) < r && Math.random() < 1 / ++n) best = o; } return best; }
  closest(list, p, skip) { let b = null, d = 1e9; for (const o of list) { const q = dist(o.pos, p); if (q < d && o !== skip) { d = q; b = o; } } return b && { o: b, d }; }
  /** nearest open water, looked for in a widening star */
  shore(p) { const W = this.G.world; for (const r of [0, 3, 6, 10, 15, 22, 31, 42]) for (let k = 0, n = r ? 12 : 1; k < n; k++) { const a = k / n * 6.283 + r, x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r; if (W.height(x, z) < W.water - .12) return { x, y: W.water, z, d: r }; } return null; }
  silence() { for (const k in this.L) this.L[k].set(0, null, .4); }

  update(dt, ear, room) {
    this.t += dt; if ((this.gustT -= dt) <= 0) { this.gustT = R(2.5, 7); this.gustTo = Math.random() ** 1.3; } this.gust += (this.gustTo - this.gust) * Math.min(1, dt * .5); this.purrT -= dt; if ((this.acc += dt) < .2) return; const d = this.acc; this.acc = 0;
    const G = this.G, W = G.world, M = this.M, L = this.L, { sky, weather } = G; if (!W) return; if (!this.places) this.world(); const P = this.places, wind = weather?.wind ?? .3, snow = weather?.snow ?? 0, night = sky?.night ?? 0, h = sky?.hours ?? 12, ground = W.height(ear.x, ear.z), up = clamp((ear.y - 1.6 - Math.max(ground, W.water)) / 9), high = clamp((ear.y - 10) / 28), forest = W.sample(ear.x, ear.z, 3), g = this.gust, day = 1 - night;
    // ---- beds
    const open = 1 - .35 * forest, w = (.25 + .9 * wind) * (.62 + .6 * g) * open * (1 + .5 * high + .5 * up); L.wind.set(clamp(w, 0, 1.7)); L.gust.set(clamp((wind - .24) * 1.25 + .3 * up * g + .25 * high) * (.35 + .9 * g) * 1.1); L.hush.set(snow * (.95 - .3 * wind)); L.forest.set(ss(.15, .8, forest) * (.30 + .9 * wind) * (.6 + .6 * g));
    { const rn = weather?.v?.rain ?? 0; if (rn > .02) makeRain(M); if (M.rainMade) { const hard = this.over && !/open|water/.test(this.over) ? { tile: 1, wood: .8, thatch: .45, cloth: .7 }[this.over] ?? .7 : 0; L.rain.set(rn * (room ? .5 : hard ? .75 : 1)); L.roof.set(room ? rn * hard : 0); L.roofOut.set(room ? 0 : rn * hard * .8); } }
    L.whistle.set(room ? clamp(.10 + wind * 1.1) * (.3 + .9 * g) : 0); L.whistleOut.set(room ? 0 : ss(.55, 1, wind) * .5 * g);
    if (this.t - (this.shoreT ?? -9) > .6) { this.shoreT = this.t; this.water = this.shore(ear); } const s = this.water; L.lake.set(s ? (1 - ss(20, 44, s.d)) * (.55 + .6 * wind) : 0, s); L.brook.set(P.koi && dist(P.koi.pos, ear) < 30 ? .8 : 0, P.koi && { x: P.koi.pos.x, y: P.koi.pos.y, z: P.koi.pos.z });
    // ---- fires, kettle, people, cat
    const fires = W.fires.filter(f => f.on).map(f => ({ f, d: f.pos.distanceTo(ear) })).filter(f => f.d < 22).sort((a, b) => a.d - b.d); [L.fireA, L.fireB].forEach((l, i) => { const f = fires[i]; if (f && l.key !== f.f) { if (l.nodes && l.v > .02) { l.set(0, null, .15); l.v = 0; l.key = null; return; } l.key = f.f; } l.set(f ? (f.f.obj?.name.startsWith('campfire') ? 1.25 : 1) : 0, f?.f.pos, .4); });
    const hearth = room && fires.find(f => W.roomAt(f.f.pos) === room && /minka|teahouse|machiya/.test(f.f.kind)); L.kettle.set(hearth ? .9 : 0, hearth && { x: hearth.f.pos.x, y: hearth.f.pos.y + .35, z: hearth.f.pos.z });
    const nb = this.closest(P.houses, ear, room?.obj), awake = ss(6.2, 8, h) * (1 - ss(20.5, 22.5, h)); L.murmur.set(nb && nb.d < 28 ? awake * (1 - ss(14, 28, nb.d)) * (h > 17 ? 1 : .75) : 0, nb && { x: nb.o.pos.x, y: nb.o.pos.y + 1.4, z: nb.o.pos.z }, 2);
    const cat = this.cat(ear); L.purr.set(cat && cat.d < 3.2 ? (this.purrT > 0 ? 1.5 : room ? .55 : .3) : 0, cat?.pos, 1.2); if (G.state !== 'play') return;
    // ---- rare sounds
    const around = (r0, r1, y) => { const a = R(0, 6.283), r = R(r0, r1), x = ear.x + Math.cos(a) * r, z = ear.z + Math.sin(a) * r; return { x, y: Math.max(W.height(x, z), 0) + y, z }; }, calm = 1 - clamp(snow * .7 + wind * .5);
    this.every('crow', d, day > .6 && wind < .8, 28, 80, () => { const p = around(28, 70, 14), n = R(1, 4) | 0; for (let i = 0; i < n; i++) M.play('crow', { pos: p, delay: i * R(.55, .8), gain: .9, variant: n > 1 ? 1 : -1, vary: .03 }); });
    this.every('bird', d, day > .7 && calm > .35 && !up, forest > .3 ? 7 : 12, forest > .3 ? 22 : 34, () => { const p = around(8, 26, 5), k = R(0, 9) | 0, n = R(1, 3.6) | 0; for (let i = 0; i < n; i++) M.play('bird', { pos: p, variant: k, delay: i * R(1.8, 2.8), vary: .02 }); });
    this.every('owl', d, night > .8 && wind < .7, forest > .3 ? 22 : 45, forest > .3 ? 60 : 110, () => M.play('owl', { pos: around(25, 60, 9), vary: .02 }));
    this.every('tree_creak', d, forest > .25, 14 - 8 * wind, 40 - 20 * wind, () => { const o = this.near(P.trees, ear, 24); if (o) M.play('tree_creak', { pos: { x: o.pos.x, y: o.pos.y + 4, z: o.pos.z }, gain: .6 + .6 * wind }); });
    this.every('snow_lump', d, true, 16, 48, () => { const o = this.near(P.trees, ear, 26); if (o) M.play('snow_lump', { pos: { x: o.pos.x, y: o.pos.y + 1, z: o.pos.z } }); });
    this.every('bamboo', d, P.bamboo.length > 0, 3.2 - 2 * wind, 9 - 5 * wind, () => { const o = this.near(P.bamboo, ear, 22); if (o) M.play('bamboo', { pos: { x: o.pos.x, y: o.pos.y + 3, z: o.pos.z }, gain: .5 + .7 * g }); });
    this.every('chime', d, wind > .12, 6 - 3 * wind, 20 - 9 * wind, () => { const c = this.closest(P.houses, ear); if (!c || c.d > 26) return; const o = c.o, p = { x: o.pos.x + Math.sin(o.ry) * 4.2, y: o.pos.y + 2.5, z: o.pos.z + Math.cos(o.ry) * 4.2 }; let t = 0; for (let i = 0, n = R(2, 6) | 0; i < n; i++, t += R(.12, .7)) M.play('chime', { pos: p, delay: t, gain: R(.4, 1), vary: 0 }); });
    this.every('shishi', d, !!P.tea && dist(P.tea.pos, ear) < 34, 13, 21, () => { const a = P.tea.pos, b = P.koi?.pos ?? a; M.play('shishi', { pos: { x: a.x * .45 + b.x * .55, y: a.y + .5, z: a.z * .45 + b.z * .55 } }); });
    this.every('roof_snow', d, !!nb || !!room, room ? 35 : 45, room ? 95 : 130, () => { const o = room?.obj ?? (nb.d < 22 ? nb.o : null); if (o) M.play('roof_snow', { pos: { x: o.pos.x + R(-3, 3), y: o.pos.y + 4.5, z: o.pos.z + R(-4, 4) }, gain: room ? 1.7 : 1 }); });
    if (!room) return; const inside = () => ({ x: room.center.x + R(-1, 1) * room.half.x * .8, y: room.center.y + R(.2, 1) * room.half.y, z: room.center.z + R(-1, 1) * room.half.z * .8 });
    this.every('creak', d, true, 6 - 2 * wind, 19 - 7 * wind, () => M.play('creak', { pos: inside(), gain: .7 + .5 * wind })); this.every('shoji', d, wind * g > .06, 6 - 3 * wind, 18 - 9 * wind, () => M.play('shoji', { pos: inside(), gain: .45 + 1.1 * wind * g }));
    this.every('neighbour', d, h > 15 && h < 23.2 && G.audio?.music?.state === 'silence', 35, 120, () => { const n = this.closest(P.houses, ear, room.obj); if (n && n.d < 45) M.play('neighbour', { pos: { x: n.o.pos.x, y: n.o.pos.y + 1.2, z: n.o.pos.z }, gain: 1.6, vary: 0, ref: 9 }); });
  }
  cat(ear) { const src = this.G.life?.cats ?? this.G.world.layout.cats ?? []; let best = null, d = 1e9; for (const c of src) { const p = c.pos ?? c.position ?? c, y = p.y ?? this.G.world.height(p.x, p.z), q = Math.hypot(p.x - ear.x, y + 1.2 - ear.y, p.z - ear.z); if (q < d) { d = q; best = { pos: { x: p.x, y: y + .2, z: p.z }, d: q }; } } return best; }
}
