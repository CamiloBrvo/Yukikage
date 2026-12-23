// The sound desk: buses, generated reverbs, one bank of short sounds, spatial voices with a hard limit, and seamless loops.
const BASE = import.meta.env.BASE_URL + 'audio/', clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const MAX_VOICES = 32;
/* distance at which a sound keeps its full level, in metres (default 2.5) */
const REF = { bonsho: 26, crow: 15, bird: 9, owl: 14, tree_creak: 7, snow_lump: 6, roof_snow: 6, chime: 5, shishi: 5, bamboo: 6, neighbour: 6, suzu: 6, clap: 4, parry: 5, block: 4, alert: 9, draw: 4, splash_big: 5, death: 99, hit_flesh: 4, hit_heavy: 5, hit_wood: 4, hit_metal: 4 };
/* share sent to the reverb of the place */
const SEND = { bonsho: .5, crow: .3, owl: .3, parry: .35, draw: .25, block: .25, hit_wood: .25, hit_metal: .3, suzu: .25, clap: .3, alert: .3, splash_big: .25 };

/** noise that dies away: the first moments are bright, the end is dark */
function impulse(ctx, t60, dark, pre, level) { const sr = ctx.sampleRate, n = Math.ceil((t60 + pre) * sr), b = ctx.createBuffer(2, n, sr), o = Math.round(pre * sr); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let lp = 0, e = 0; for (let i = o; i < n; i++) { const t = (i - o) / sr, k = 1 - Math.exp(-6.283 * Math.max(350, dark * Math.exp(-t / (t60 * .3))) / sr); lp += (Math.random() * 2 - 1 - lp) * k; d[i] = lp / Math.sqrt(k) * Math.exp(-6.9 * t / t60) * Math.min(1, t / .006); e += d[i] * d[i]; } const g = level / Math.sqrt(e || 1); for (let i = 0; i < n; i++) d[i] *= g; } return b; }

export class Mixer {
  constructor(G) { this.G = G; this.ctx = null; this.voices = new Set(); this.last = {}; this.buffers = {}; this.meta = null; this.stats = { played: 0, dropped: 0 }; this.pos = { x: 0, y: 0, z: 0 }; this.room = null; this.prefetch(); }
  async prefetch() { try { this.meta = await fetch(BASE + 'audio.json').then(r => r.json()); this.raw = await fetch(BASE + 'sfx.m4a').then(r => r.arrayBuffer()); } catch (e) { console.warn('[audio] no sound bank', e.message); } this.fetched = true; if (this.ctx) this.decodeBank(); }
  /** must run inside a user gesture (or where autoplay is allowed) */
  unlock() {
    if (this.ctx) { if (this.ctx.state === 'suspended' && !document.hidden) this.ctx.resume().catch(() => {}); return; } const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; const c = this.ctx = new AC({ latencyHint: 'interactive' }), g = (v, to) => { const n = c.createGain(); n.gain.value = v; if (to) n.connect(to); return n; };
    const lim = this.limiter = c.createDynamicsCompressor(); lim.threshold.value = -7; lim.knee.value = 5; lim.ratio.value = 14; lim.attack.value = .002; lim.release.value = .18; lim.connect(c.destination);
    this.master = g(1, lim); this.music = g(1, this.master); this.sfx = g(1, this.master); this.ui = g(1, this.sfx); this.world = g(1, this.sfx); this.inside = g(1, this.world); this.outGain = g(1, this.world); this.outLP = c.createBiquadFilter(); this.outLP.type = 'lowpass'; this.outLP.frequency.value = 18000; this.outLP.Q.value = .4; this.outLP.connect(this.outGain); this.outside = g(1, this.outLP);
    const verb = (b, to) => { const v = c.createConvolver(); v.normalize = false; v.buffer = b; v.connect(to); return g(1, v); }; this.verbs = { air: verb(impulse(c, .5, 3200, .012, .35), this.outside), mountain: verb(impulse(c, 3.2, 1500, .16, .8), this.outside), house: verb(impulse(c, .55, 3600, .006, .75), this.inside), hall: verb(impulse(c, 1.5, 3000, .014, .9), this.inside) };
    this.volumes(true); if (this.fetched) this.decodeBank(); this.onUnlock?.();
  }
  async decodeBank() { if (this.bank || !this.raw) return; const raw = this.raw; this.raw = null; const b = await this.ctx.decodeAudioData(raw), d = b.getChannelData(0); let i = 0; const n = b.sampleRate * .4; while (i < n && Math.abs(d[i]) < .3) i++; this.shift = i < n ? i / b.sampleRate - .1 : 0; this.bank = b; }   // the bank starts with a click at .1 s: it gives away the codec delay
  volumes(now) { if (!this.ctx) return; const s = this.G.settings, v = x => clamp(x ?? 1) ** 1.6, t = this.ctx.currentTime, k = now ? .001 : .12, p = this.G.state === 'pause'; this.music.gain.setTargetAtTime(v(s.music) * (p ? .35 : 1) * 1.1, t, k); this.sfx.gain.setTargetAtTime(v(s.sfx) * 1.15, t, k); this.world.gain.setTargetAtTime(p ? .08 : 1, t, k * 2); }
  get now() { return this.ctx?.currentTime ?? 0; }

  /** ear at the head of the hero, turned like the camera. shut = how closed the room is, 0..1 */
  listen(pos, m, room, shut) { this.pos = pos; this.room = room; const L = this.ctx.listener, t = this.now, f = [-m[8], -m[9], -m[10]], u = [m[4], m[5], m[6]]; if (L.positionX) { const s = (p, v) => p.setTargetAtTime(v, t, .03); s(L.positionX, pos.x); s(L.positionY, pos.y); s(L.positionZ, pos.z); s(L.forwardX, f[0]); s(L.forwardY, f[1]); s(L.forwardZ, f[2]); s(L.upX, u[0]); s(L.upY, u[1]); s(L.upZ, u[2]); } else { L.setPosition(pos.x, pos.y, pos.z); L.setOrientation(...f, ...u); }
    if (this.shut !== shut) { this.shut = shut; this.outLP.frequency.setTargetAtTime(18000 * (520 / 18000) ** shut, t, .22); this.outGain.gain.setTargetAtTime(1 - .52 * shut, t, .25); } }
  /** which side of the walls is a point on, as heard from here */
  side(pos) { const r = pos && this.G.world ? this.G.world.roomAt(pos) : this.room; return { bus: r && r === this.room ? this.inside : this.outside, muffled: !!r && r !== this.room && !this.room, room: r }; }

  /** plays one variation. opts: pos (none = at the ear), gain, rate, vary, delay, offset, ui, ref, send. Returns { stop(fade) } or null */
  play(name, { pos = null, gain = 1, rate = 1, vary = .05, delay = 0, offset = 0, ui = false, ref = REF[name] ?? 2.5, send = SEND[name] ?? .12, variant = -1 } = {}) {
    const list = this.meta?.sfx?.[name]; if (!this.bank || !list || this.ctx.state !== 'running') return null; const c = this.ctx, P = this.pos, d = pos ? Math.hypot(pos.x - P.x, pos.y - P.y, pos.z - P.z) : 0, level = gain * (d > ref ? ref / d : 1); if (level < .012) return null;
    if (this.voices.size >= MAX_VOICES) { let q = null; for (const v of this.voices) if (!q || v.level * (v.end - this.now + .2) < q.level * (q.end - this.now + .2)) q = v; if (q.level > level * 1.5) { this.stats.dropped++; return null; } q.stop(.02); this.voices.delete(q); }
    let i = variant >= 0 ? variant % list.length : Math.random() * list.length | 0; if (variant < 0 && list.length > 1 && i === this.last[name]) i = (i + 1 + (Math.random() * (list.length - 1) | 0)) % list.length; this.last[name] = i;
    const [at, len, g0] = list[i], src = c.createBufferSource(), g = c.createGain(), t = c.currentTime + delay, r = rate * (1 + (Math.random() * 2 - 1) * vary), nodes = [src, g]; src.buffer = this.bank; src.playbackRate.value = r; g.gain.value = g0 * gain * (1 + (Math.random() - .5) * vary * 3); src.connect(g); let out = g;
    const s = ui ? { bus: this.ui } : this.side(pos); if (s.muffled) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 900; out.connect(f); out = f; nodes.push(f); g.gain.value *= .6; }
    if (pos && d > 1.9) { const p = c.createPanner(); p.panningModel = d < 14 ? 'HRTF' : 'equalpower'; p.distanceModel = 'inverse'; p.refDistance = ref; p.rolloffFactor = 1; p.maxDistance = 1000; if (p.positionX) { p.positionX.value = pos.x; p.positionY.value = pos.y; p.positionZ.value = pos.z; } else p.setPosition(pos.x, pos.y, pos.z); out.connect(p); out = p; nodes.push(p); if (d > 25) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = clamp(16000 * 25 / d, 1400, 16000); out.connect(f); out = f; nodes.push(f); } }
    out.connect(s.bus); if (!ui && send) { const e = c.createGain(); e.gain.value = send; out.connect(e); const inn = s.bus === this.inside && this.room; e.connect(inn ? (Math.max(this.room.half.x, this.room.half.z) > 4.6 ? this.verbs.hall : this.verbs.house) : g0 * gain > .25 && send > .2 ? this.verbs.mountain : this.verbs.air); nodes.push(e); }
    const dur = Math.max(.01, len - offset); src.start(t, at + this.shift + offset, dur); this.stats.played++;
    const v = { name, level, end: t + dur / r, stop: (f = .05) => { const n = c.currentTime; g.gain.cancelScheduledValues(n); g.gain.setTargetAtTime(0, n, f / 3); try { src.stop(n + f * 1.5); } catch { /* already over */ } } }; this.voices.add(v); src.onended = () => { this.voices.delete(v); for (const n of nodes) n.disconnect(); }; return v;
  }

  async buffer(file) { return this.buffers[file] ??= fetch(BASE + file).then(r => r.arrayBuffer()).then(b => this.ctx.decodeAudioData(b)).catch(e => (console.warn('[audio]', file, e.message), null)); }
}

/** an endless layer. wide = two decorrelated copies left and right; otherwise a point in space. It costs nothing while silent. */
export class Loop {
  constructor(M, name, { wide = false, ref = 2, bus = null } = {}) { Object.assign(this, { M, name, wide, ref, bus }); this.v = 0; this.nodes = null; this.pos = null; }
  async start() {
    if (this.nodes || this.wait) return; this.wait = true; const M = this.M, c = M.ctx, m = M.meta.loops[this.name], b = m && await M.buffer(`loop_${this.name}.m4a`); this.wait = false; if (!b || this.nodes || this.v < .004) return;
    const g = c.createGain(), srcs = [], extra = []; g.gain.value = 0; for (let k = 0; k < (this.wide ? 2 : 1); k++) { const s = c.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = m.pad / 2; s.loopEnd = m.pad / 2 + m.s; if (this.wide) { const p = c.createStereoPanner(); p.pan.value = k ? .75 : -.75; s.connect(p); p.connect(g); extra.push(p); s.playbackRate.value = k ? 1.013 : 1; } else s.connect(g); s.start(c.currentTime, m.pad / 2 + (k ? m.s * .47 : Math.random() * m.s)); srcs.push(s); }
    let out = g; if (!this.wide) { const p = this.pan = c.createPanner(); p.panningModel = 'HRTF'; p.refDistance = this.ref; p.rolloffFactor = 1.1; g.connect(p); out = p; extra.push(p); this.place(true); } this.nodes = { g, srcs, out, extra, k: m.g * (this.wide ? .8 : 1) }; this.route(); g.gain.setTargetAtTime(this.v * this.nodes.k, c.currentTime, .5);
  }
  route() { const M = this.M, to = this.bus ? M[this.bus] : this.pos ? M.side(this.pos).bus : M.outside; if (this.nodes && this.to !== to) { this.nodes.out.disconnect(); this.nodes.out.connect(to); this.to = to; } }
  place(now) { const p = this.pan, q = this.pos, t = this.M.now; if (!p || !q) return; if (p.positionX) for (const [a, v] of [[p.positionX, q.x], [p.positionY, q.y], [p.positionZ, q.z]]) now ? a.value = v : a.setTargetAtTime(v, t, .25); else p.setPosition(q.x, q.y, q.z); }
  /** target level 0..1+, optional new position, tau = seconds of the change */
  set(v, pos = null, tau = .8) { if (pos) { const far = !this.pos || Math.hypot(pos.x - this.pos.x, pos.z - this.pos.z) > .05; this.pos = { x: pos.x, y: pos.y, z: pos.z }; if (far) this.place(); } this.v = v; if (v > .004) { this.idle = 0; if (!this.nodes) this.start(); else { this.route(); this.nodes.g.gain.setTargetAtTime(v * this.nodes.k, this.M.now, tau); } } else if (this.nodes) { this.nodes.g.gain.setTargetAtTime(0, this.M.now, tau * .6); if ((this.idle = (this.idle ?? 0) + 1) > 60) this.stop(); } }
  stop() { const n = this.nodes; if (!n) return; this.nodes = this.pan = this.to = null; for (const s of n.srcs) { s.stop(); s.disconnect(); } n.g.disconnect(); for (const e of n.extra) e.disconnect(); }
}
