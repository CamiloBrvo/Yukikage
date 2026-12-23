// The musician: chooses what to play and, just as important, when to be silent. Long pieces are streamed; the combat loop is three stems layered by intensity.
const BASE = import.meta.env.BASE_URL + 'audio/', R = (a, b) => a + Math.random() * (b - a), clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const STEMS = ['combat_bed', 'combat_drums', 'combat_lead'];

export class Music {
  constructor(G, M) { this.G = G; this.M = M; this.decks = []; this.cur = null; this.wait = 2; this.heat = 0; this.level = 0; this.fight = null; this.combat = false; this.lastHouse = -1e9; this.flip = Math.random() < .5; this.t = 0; this.inRoom = 0; this.coolT = 0; }
  /** 'silence' or the name of the piece */
  get state() { return this.fight ? 'combat' : this.cur?.name ?? 'silence'; }
  deck() { let d = this.decks.find(d => !d.name); if (!d && this.decks.length < 3) { const el = new Audio(), c = this.M.ctx, g = c.createGain(); el.preload = 'auto'; g.gain.value = 0; c.createMediaElementSource(el).connect(g); g.connect(this.M.music); d = { el, g, name: null }; el.addEventListener('ended', () => this.free(d, true)); el.addEventListener('error', () => { if (d.name) this.free(d, true); }); this.decks.push(d); } if (!d) { d = this.decks.find(x => x !== this.cur); this.free(d); } return d; }
  free(d, ended) { if (!d.name) return; clearTimeout(d.timer); d.el.pause(); const n = d.name; d.name = null; if (this.cur === d) { this.cur = null; if (ended) this.wait = n === 'title' ? 12 : n === 'house' ? R(70, 130) : R(50, 105); } }
  start(name, fade = 1.2, gain = 1) { const M = this.M, t = M.now; this.stop(3); const d = this.deck(); d.name = name; d.el.src = `${BASE}${name}.m4a`; d.el.currentTime = 0; d.g.gain.cancelScheduledValues(t); d.g.gain.setValueAtTime(0, t); d.g.gain.linearRampToValueAtTime(gain, t + fade); d.el.play().catch(() => this.free(d)); this.cur = d; if (name === 'house') this.lastHouse = this.t; return d; }
  /** lets the current piece melt away */
  stop(fade = 4) { const d = this.cur; if (!d) return; this.cur = null; const t = this.M.now, g = d.g.gain; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.setTargetAtTime(0, t, fade / 4); clearTimeout(d.timer); d.timer = setTimeout(() => this.free(d), fade * 1000 + 300); }

  // ---- combat
  /** fetches and decodes the stems ahead of the first blow */
  prepare() { this.coolT = 150; return this.stems ??= Promise.all(STEMS.map(n => fetch(`${BASE}${n}.m4a`).then(r => r.arrayBuffer()).then(b => this.M.ctx.decodeAudioData(b)))).catch(() => (this.stems = null)); }
  async engage() { if (this.combat) return; this.combat = true; this.heat = Math.max(this.heat, .35); this.stop(1.6); const b = await this.prepare(); if (!b || !this.combat || this.fight) return; const M = this.M, c = M.ctx, t = c.currentTime + .06, m = M.meta.music.combat_bed, out = c.createGain(); out.gain.setValueAtTime(0, t); out.gain.linearRampToValueAtTime(1, t + .35); out.connect(M.music);
    const from = m.pad + (Math.random() < .5 ? 0 : 32 * 60 / m.bpm * 1); const layers = b.map((buf, i) => { const s = c.createBufferSource(), g = c.createGain(); s.buffer = buf; s.loop = true; s.loopStart = m.pad / 2; s.loopEnd = m.pad / 2 + m.s; g.gain.value = i ? 0 : 1; s.connect(g); g.connect(out); s.start(t, from); return { s, g }; }); this.fight = { out, layers, t0: t, bar: 240 / m.bpm }; this.level = -1; }
  /** ends on the next bar line */
  disengage(quiet = false) { this.combat = false; const f = this.fight; this.fight = null; this.wait = R(40, 65); if (!f) return; const c = this.M.ctx, n = c.currentTime, bar = quiet ? n : f.t0 + Math.ceil((n - f.t0) / f.bar) * f.bar, e = quiet ? .5 : .9; f.out.gain.cancelScheduledValues(n); f.out.gain.setValueAtTime(1, Math.max(n, bar - .05)); f.out.gain.setTargetAtTime(0, bar, e); for (const l of f.layers) l.s.stop(bar + e * 7); f.layers[0].s.onended = () => { f.out.disconnect(); for (const l of f.layers) { l.s.disconnect(); l.g.disconnect(); } }; if (!quiet) this.M.play('calm', { ui: true, delay: bar - n + .15, vary: 0 }); }
  blow(k) { this.heat = clamp(this.heat + k); }
  mix() { const h = this.heat, f = this.fight; if (!f || Math.abs(h - this.level) < .03) return; this.level = h; const t = this.M.now, s = (i, v) => f.layers[i].g.gain.setTargetAtTime(v, t, .7); s(0, 1); s(1, clamp((h - .12) / .35) ** .7); s(2, clamp((h - .42) / .35) ** .7); }

  nudge(max) { if (!this.cur) this.wait = Math.min(this.wait, max); }
  update(dt) {
    const G = this.G; this.t += dt; if (G.state === 'pause' || G.state === 'loading') return;
    if (G.state === 'title') { if (this.combat || this.fight) this.disengage(true); if (this.cur && this.cur.name !== 'title') this.stop(2.5); if (!this.cur && (this.wait -= dt) <= 0) this.start('title', .4); return; }
    if (this.cur?.name === 'title') { this.stop(16); this.wait = R(22, 34); }
    this.heat = Math.max(this.combat ? .3 : 0, this.heat - dt * .045); this.mix(); if (this.combat) return; if (this.stems && !this.fight && (this.coolT -= dt) <= 0) this.stems = null;
    const room = this.M.room; this.inRoom = room ? this.inRoom + dt : 0; const night = (G.sky?.night ?? 0) > .45 || (G.sky?.hours ?? 12) > 17, name = this.cur?.name;
    if (room) { if (name && name !== 'house' && this.inRoom > 2.5) { this.stop(5); this.wait = 3.5; } if (!this.cur && this.inRoom > 4) { if (this.t - this.lastHouse > 170) this.wait = Math.min(this.wait, 2); if ((this.wait -= dt) <= 0) this.start('house', .3, .95); } return; }
    if (name === 'house') { this.stop(6); this.wait = R(24, 45); return; }
    if (this.cur) { if ((name === 'night') !== night && this.cur.el.currentTime < 6) { this.stop(4); this.wait = 5; } return; } if (G.player?.dead) return;
    if ((this.wait -= dt) <= 0) { if (night) this.start('night', .6); else this.start((this.flip = !this.flip) ? 'day_a' : 'day_b', .6); }
  }
}
