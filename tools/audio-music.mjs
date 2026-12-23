// The six pieces of Yukikage, written out note by note and rendered with the instruments of audio-inst.mjs.
//   node tools/audio-music.mjs [names...]        renders to $TMPDIR/yukikage-audio/*.wav (32-bit float), tools/audio-build.mjs encodes them
// Notation: "A4:1 Bb4~:.5@.8 D3+D4:2 r:1"  = pitch(+pitch), ornaments ( ~ vibrato  / pressed or scooped up  \ let down  ^ pushed up  ! breathy  * tremolo  . damped ), length in beats, optional velocity.
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
import { SR, rng, clamp, lerp, smooth, db, buf, Mix, add, mul, filt, wrap, convolve, impulse, lufs, peak, toDb, wav, Biquad } from './audio-dsp.mjs';
import { hz, midi, koto, body, shamisen, shaku, strings, taiko, rin, bonsho } from './audio-inst.mjs';
export const OUT = (process.env.TMPDIR || '/tmp/') + 'yukikage-audio/';

/** text -> [{ t, d (beats), n: [midi], art, v }] */
export function parse(s, v0 = .7) { const out = []; let t = 0; for (const w of s.replace(/\|/g, ' ').trim().split(/\s+/)) { const m = /^(r|[A-G][b#]?-?\d(?:\+[A-G][b#]?-?\d)*)([~/\\^!*.]*):([\d.]+)(?:@([\d.]+))?$/.exec(w); if (!m) throw Error('bad token ' + w); const d = +m[3]; if (m[1] !== 'r') out.push({ t, d, n: m[1].split('+').map(midi), art: m[2], v: +(m[4] ?? v0) }); t += d; } out.len = t; return out; }

/** one piece: a timeline in beats with a gentle tempo map, one dry stereo bus per family and a shared hall */
class Piece {
  constructor(name, { bpm, bars, beats = 4, tail = 6, seed = 1, human = .012, rubato = .02, lead = .3 }) { Object.assign(this, { name, bpm, bars, beats, seed, human, tail, lead }); this.r = rng(seed); this.last = new Map(); this.kotoN = [];
    const n = bars * beats, T = [lead]; for (let i = 0; i < n + 64; i++) { const ph = (i / beats) % 4 / 4; T.push(T[i] + 60 / bpm * (1 + rubato * Math.cos(ph * Math.PI * 2) * 1.2 + (rubato && i > n - 6 && i < n ? (i - n + 6) * rubato * 1.6 : 0))); } this.T = T; this.sec = this.at(n) + tail; this.bus = {}; }
  at(b) { const i = Math.floor(b); return lerp(this.T[i], this.T[i + 1], b - i); }
  b(k) { return this.bus[k] ??= { dry: new Mix(this.sec), wet: new Mix(this.sec) }; }
  /** adds a mono sound to a bus with its share of hall */
  put(k, s, t, g = 1, pan = 0, send = .35) { const b = this.b(k); b.dry.add(s, t, g, pan); b.wet.add(s, t, g * send, pan * .5); }
  koto(bar, text, { v = .62, g = 1, pan = -.12, send = .34, tr = 0 } = {}) { for (const e of parse(text, v)) for (const [i, n] of e.n.entries()) { const b = bar * this.beats + e.t; if (e.art.includes('*')) { const N = Math.round(e.d * 60 / this.bpm * 11); for (let k = 0; k < N; k++) this.kotoN.push({ t: this.at(b + e.d * k / N) + this.r.n() * .004, n: n + tr, v: e.v * (.38 + .42 * Math.sin(Math.PI * (k + .5) / N)) * (k % 2 ? .85 : 1), art: '', g, pan, send, cut: 1.6 }); continue; }
        this.kotoN.push({ t: this.at(b) + this.r.n() * this.human + i * .016, n: n + tr, v: clamp(e.v * this.r.r(.9, 1.08) * (i && i < e.n.length - 1 ? .8 : 1), .05, 1), art: i === e.n.length - 1 ? e.art : '', g, pan, send, cut: 9 }); } return this; }
  /** run across the open strings, from -> to, slowing or gathering */
  gliss(bar, beat, scale, from, to, beats, { v = .45, g = .8, ease = 1.25, send = .4 } = {}) { const a = midi(from), z = midi(to), ns = []; for (let m = Math.min(a, z); m <= Math.max(a, z); m++) if (scale.includes(m % 12)) ns.push(m); if (a > z) ns.reverse(); ns.forEach((n, i) => { const k = i / (ns.length - 1); this.kotoN.push({ t: this.at(bar * this.beats + beat + beats * k ** ease), n, v: v * (.7 + .4 * Math.sin(Math.PI * k)), art: '', g, pan: -.2 + .3 * k, send, cut: 5 }); }); return this; }
  finishKoto() { const ns = this.kotoN.sort((a, b) => a.t - b.t), dry = this.b('koto').dry, wet = this.b('koto').wet; ns.forEach((e, i) => { const nx = ns.slice(i + 1).find(x => x.n === e.n), s = koto(hz(e.n), clamp(e.v, .05, 1), e.art, this.seed * 1000 + i, 1, e.cut), stop = nx ? nx.t - e.t : 99; if (stop < s.length / SR) { const k = Math.max(0, Math.round(stop * SR)); for (let q = k; q < s.length; q++) s[q] *= Math.exp(-(q - k) / (SR * .012)); } const p = e.pan + (e.n - 62) * .014; dry.add(s, e.t, e.g, p); wet.add(s, e.t, e.g * e.send, p * .4); }); this.bus.koto.dry.each(b => body(b, 'koto', .55)); return this; }
  /** each phrase between rests is one breath */
  shaku(bar, text, { v = .62, g = 1, pan = .16, send = .62, tr = 0 } = {}) { let ph = []; const flush = () => { if (!ph.length) return; const t0 = ph[0].t; this.put('shaku', shaku(ph.map(n => ({ ...n, t: n.t - t0 })), this.seed * 100 + Math.round(t0 * 7)), t0, g, pan, send); ph = []; };
    let end = -1; for (const e of parse(text, v)) { if (e.t > end + .01) flush(); const a = this.at(bar * this.beats + e.t) + (ph.length ? this.r.n() * .01 : 0), z = this.at(bar * this.beats + e.t + e.d); ph.push({ f: hz(e.n[0] + tr), t: a, d: z - a, v: e.v, art: e.art }); end = e.t + e.d; } flush(); return this; }
  /** chords: "D3+A3:4 | G2+D3:4" ; joined with long bows */
  pad(bar, text, { v = .3, g = 1, cut = 1000, atk = 2.4, rel = 3, trem = 0, send = .5, k = 'pad' } = {}) { for (const e of parse(text, v)) { const a = this.at(bar * this.beats + e.t), z = this.at(bar * this.beats + e.t + e.d), t0 = Math.max(0, a - atk * .3), s = strings(e.n.map(n => hz(n)), z - t0 - .3, { v: e.v, atk, rel, cut, trem, seed: this.seed * 50 + Math.round(a) }); this.b(k).dry.put(s, g, t0); this.b(k).wet.put(s, g * send, t0); } return this; }
  shami(bar, text, { v = .75, g = 1, pan = .1, send = .16, k = 'shami', tr = 0 } = {}) { for (const e of parse(text, v)) { const b = bar * this.beats + e.t; if (e.art.includes('*')) { const N = Math.round(e.d * 4); for (let i = 0; i < N; i++) for (const n of e.n) this.put(k, shamisen(hz(n + tr), e.v * (.6 + .4 * (i + 1) / N), '', this.seed + i + Math.round(b * 9), .5), this.at(b + i / 4) + this.r.n() * .003, g, pan, send); continue; } e.n.forEach((n, i) => this.put(k, shamisen(hz(n + tr), clamp(e.v * this.r.r(.92, 1.06)), e.art, this.seed + Math.round(b * 13) + i, Math.max(.35, e.d * 60 / this.bpm * 2.2)), this.at(b) + this.r.n() * this.human * .5 + i * .009, g, pan, send)); } return this; }
  /** drum pattern: one character per step (div steps per beat). 1-9 = strength */
  drum(bar, kind, pat, { div = 4, g = 1, pan = 0, send = .3, k = 'drums' } = {}) { const p = pat.replace(/[\s|]/g, ''); [...p].forEach((c, i) => { if (!/[1-9]/.test(c)) return; const v = clamp(+c / 9 * this.r.r(.93, 1.05), .08, 1); this.put(k, taiko(kind, v, this.seed + i % 7 + kind.length * 10), this.at(bar * this.beats + i / div) + this.r.n() * this.human * .35, g, pan, send); }); return this; }
  rin(bar, beat, note, { v = .5, g = 1, pan = .3, len = 8, send = .6 } = {}) { this.put('bell', rin(hz(note), v, len, this.seed + Math.round(bar)), this.at(bar * this.beats + beat), g, pan, send); return this; }
  /** hall + balance; loop = fold the tail onto the start */
  render({ room = {}, gains = {}, only = null, loop = false, target = -20, gain = null } = {}) { if (this.kotoN.length && !this.done) { this.finishKoto(); this.done = true; } const m = new Mix(this.sec), w = new Mix(this.sec); for (const k in this.bus) { if (only && !only.includes(k)) continue; m.put(this.bus[k].dry, gains[k] ?? 1); w.put(this.bus[k].wet, gains[k] ?? 1); }
    const [iL, iR] = impulse({ t60: 3.1, hi: 1.3, pre: .028, seed: this.seed + 5, cut: 6500, low: 170, ...room }), a = convolve(w.L, iL, iR), b = convolve(w.R, iR, iL); for (const [s, g] of [[a, .75], [b, .75]]) m.put({ L: s.L.subarray(0, m.L.length), R: s.R.subarray(0, m.L.length) }, g * 1.15);
    m.each(x => { filt(x, 'hp', 34, .6); filt(x, 'peak', 2900, .8, -1.5); filt(x, 'hs', 8500, .7, -2); }); if (loop) { const s = this.at(this.bars * this.beats) - this.lead, o = new Mix(1); o.L = wrap(m.L, s); o.R = wrap(m.R, s); o.s = s; Object.assign(m, o); }
    else m.each(x => mul(x, t => 1 - smooth(this.sec - 3.5, this.sec - .05, t)));
    if (gain !== null) { m.each(x => mul(x, gain)); m.gain = gain; return m; } for (let i = 0; i < 3; i++) { const L = lufs([m.L, m.R]); m.each(x => mul(x, db(target - L))); m.limit(db(-3)); } return m; }
}
const HIRA_D = [2, 3, 7, 9, 10], YO_G = [7, 9, 11, 2, 4], IN_E = [4, 5, 9, 11, 2], HIRA_B = [11, 1, 2, 6, 7], HIRA_A = [9, 11, 0, 4, 5];

export const PIECES = {
  /** 1. Yukikage: the theme. Koto figure, shakuhachi melody over G minor / E flat / open D. */
  title() {
    const p = new Piece('title', { bpm: 60, bars: 31, seed: 11, rubato: .022 }), A = `D3:1@.6 A3:.5 D4:.5 Eb4:.5 D4:.5 A3:1 | G3:1@.6 D4:.5 G4:.5 A4:.5 Bb4~:1.5 | Eb3:1@.6 Bb3:.5 Eb4:.5 G4:.5 Bb4:.5 A4:1 | D3:1@.6 A3:.5 D4:.5 A4~:2 |
      G3:1@.6 D4:.5 G4:.5 Bb4:.5 A4:.5 G4:1 | Eb3:1@.6 Bb3:.5 G4:.5 Eb4:1 D4:1 | A2:1@.6 A3:.5 D4:.5 Eb4:.5 D4:.5 A3:1 | D3:1@.6 A3:1 D4~:2`;
    p.rin(0, 0, 'D6', { v: .5 }).koto(1, A, { v: .58, g: 1.25 }).pad(3, 'Eb3+Bb3:4@.13 | D3+A3:4@.16 | G2+D3+Bb3:4@.2 | Eb3+Bb3+G3:4@.2 | D3+A3:8@.2', { cut: 800 });
    p.koto(9, A, { v: .5, g: 1.05 }).pad(9, 'D3+A3+D4:4 | G2+D3+Bb3:4 | Eb3+Bb3+G4:4 | D3+A3+D4:4 | G2+D3+Bb3:4 | Eb3+G3+Bb3:4 | A2+D3+A3:4 | D3+A3+D4:4', { v: .27, cut: 950 });
    p.shaku(9, `A4/:2 Bb4:.5 A4:.5 G4:1 | D5~:2.5 Bb4:.5 A4:.5 G4:.5 | G4:1 Bb4:1 A4:.5 G4:.5 Eb4:1 | D4~\\:3 r:1 | G4:1 A4:.5 Bb4:.5 D5~:2 | Eb5/:1.5 D5:.5 Bb4:1 G4:1 | A4~:3 G4:.5 Eb4:.5 | D4~\\:3.4 r:.6`, { v: .52 });
    p.rin(17, 0, 'A5', { v: .35 }).pad(17, 'Eb3+Bb3+G4:4 | G2+D3+Bb3:4 | Eb3+Bb3+D4+G4:4 | D3+A3+D4:4 | Eb3+Bb3+G4:4 | G2+D3+Bb3+D4:4 | A2+D3+A3:4 | D3+A3+D4:4', { v: .34, cut: 1250 });
    p.koto(17, `Bb4:1 D5:.5 Eb5:.5 G5~:1.5 Eb5:.5 | D5~:2 Bb4:.5 A4:.5 G4:1 | G4:.5 Bb4:.5 Eb5:1 D5:.5 Bb4:.5 A4:1 | A4:1 D5*:2.6@.6 r:.4 | G5:1 Eb5:.5 D5:.5 Bb4:1 G4:1 | Bb4:.5 A4:.5 G4~:1 D4:2 | Eb5:.5 D5:.5 A4:1 G4:.5 Eb4:.5 D4:1 | D3+A3+D4:4`, { v: .66 });
    p.koto(17, `Eb3:1 Bb3:1 G3:2 | G2:1 D3:1 Bb3:2 | Eb3:1 Bb3:1 D4:2 | D3:1 A3:1 D3:2 | Eb3:1 Bb3:1 G3:2 | G2:1 D3:1 G3:2 | A2:2 A3:2 | D2:4`, { v: .5, g: .8 });
    p.shaku(19, `Bb4:4 | A4~\\:3.4 r:.6 | r:4 | D5!~:3.4 r:.6`, { v: .46, g: .8 }).drum(17, 'odaiko', '4...|3...|4...|3..2|4...|4...|5..3|5...', { div: 1, g: .8 });
    p.gliss(24, 2.4, HIRA_D, 'D5', 'D3', 1.5, { v: .3 }).koto(25, `D3:1 A3:.5 D4:.5 A4~:2 | G3:1 D4:.5 Bb4:.5 A4:.5 G4:1.5 | Eb3:1 Bb3:.5 G4:.5 Eb4:2 | A2:1 A3:1 D4:2 | D3:2 A3:1 D4:1 | D2+D3+A3+D4~:4`, { v: .42 });
    p.pad(25, 'D3+A3:4 | G2+D3+Bb3:4 | Eb3+Bb3+G3:4 | A2+D3+A3:4 | D3+A3+D4:7', { v: .22, cut: 800 }).shaku(25, `A4/:2 Bb4:.5 A4:.5 G4:1 | D5~:3 r:1 | G4:1.5 A4:.5 Eb4:2 | D4~\\:4.5 r:3.5`, { v: .52 }).rin(30, 0, 'D6', { v: .45 }); return p;
  },
  /** 2. Neige claire: day. Yo scale on G, open fifths, wide silences. */
  day_a() {
    const p = new Piece('day_a', { bpm: 56, bars: 33, seed: 23, rubato: .035 });
    p.koto(0, `G3:1 D4:.5 G4:.5 A4:.5 B4~:1.5 | D5:1 B4:.5 A4:.5 B4~:2 | r:4 | E3:1 B3:.5 E4:.5 G4:.5 A4~:1.5 | B4:.5 A4:.5 G4:1 E4:2 | r:4`, { v: .56 }).pad(1, 'G2+D3+A3:12@.16 | E3+B3+D4:8@.16', { cut: 750, atk: 3.5, rel: 4 });
    p.shaku(6, `D5/:2 E5:.5 D5:.5 B4:1 | A4:1 B4:.5 A4:.5 G4~\\:2 | r:4 | E4:1 G4:1 A4~:1.7 r:.3 | B4:.5 A4:.5 G4:.5 E4:.5 D4~\\:1.8 r:.2`, { v: .56 }).pad(6, 'G2+D3+B3:8@.2 | C3+G3+D4:4@.2 | A2+E3+B3:4@.2 | D3+A3+D4:7@.2', { cut: 850, atk: 3 });
    p.koto(6, `G2:4 | D3:2 G3:2 | C3:1 G3:1 D4:.5 E4:.5 G4:1 | A2:2 E3:1 B3:1 | D3:1 A3:1 D4:2`, { v: .42, g: .85 }).rin(11, 2, 'D6', { v: .28 });
    p.koto(12, `C3:1 G3:.5 D4:.5 E4:.5 G4:.5 B4~:1 | A4:.5 G4:.5 E4:1 D4:2 | r:4 | G3:.5 B3:.5 D4:.5 E4:.5 G4:.5 A4:.5 D5~:1 | E5:1 D5:.5 B4:.5 A4~:2 | r:2 B4:.5 A4:.5 G4:1 | D4+G4:4`, { v: .6 }).pad(12, 'C3+G3+D4:12@.2 | G2+D3+B3:4@.22 | A2+E3+G3:4@.2 | C3+G3+D4:4@.2 | G2+D3+A3:7@.18', { cut: 850, atk: 3, rel: 4 });
    p.shaku(20, `r:1 B4/:1 D5:1 E5~:1.5 D5:.5 B4:1 r:2 | A4:.5 B4:.5 D5~\\:2.6 r:.4 | r:4 | G4/:1 A4:.5 B4:.5 A4:1 E4:1 | G4~\\:3.4 r:.6`, { v: .54 }).koto(20, `E3:2 B3:2 | G3:1 D4:1 r:2 | C3:1 G3:1 E4:1 G4:1 | D3:1 A3:.5 D4:.5 E4:.5 A4~:1.5 | E3:2 B3:1 E4:1 | C3:1 G3:1 D4:2`, { v: .42, g: .9 }).pad(20, 'E3+B3+G3:4@.2 | G2+D3+B3:4@.2 | C3+G3+D4:4@.22 | D3+A3+D4:4@.2 | E3+B3+G3:4@.2 | C3+G3+B3:7@.2', { cut: 850, atk: 2.8 });
    p.gliss(26, 3, YO_G, 'D5', 'G3', 1.6, { v: .3 }).koto(27, `G3:1 D4:.5 G4:.5 A4:.5 B4~:1.5 | E3:1 B3:.5 G4:.5 A4:.5 D5~:1.5 | B4:.5 A4:.5 G4:1 D4:2 | r:4 | G2+D3+G3:2 D4:1 A4:1 | B4~:4`, { v: .5 }).pad(27, 'G2+D3+A3:4@.16 | E3+B3:4@.17 | C3+G3+D4:8@.18 | G2+D3+A3:7@.16', { cut: 750, atk: 3 }).rin(31, 0, 'G5', { v: .3 }); return p;
  },
  /** 3. Vent sur le lac: day. A lone shakuhachi in the in scale on E, over floating chords. */
  day_b() {
    const p = new Piece('day_b', { bpm: 52, bars: 30, seed: 37, rubato: .045 });
    p.koto(0, `E2+E3:2 B3:2 | r:4`, { v: .5 }).rin(0, 2, 'E6', { v: .3 }).pad(0, 'E3+B3:12@.16 | F3+A3+B3+E4:8@.2 | D3+A3+B3:4@.2 | E3+B3+E4:7@.2', { cut: 800, atk: 3.5, rel: 4 });
    p.shaku(1, `E4!/:3 F4:1 | E4~\\:2.8 r:1.2 | A4/:1.5 B4:.5 A4:1 F4:1 | E4:3 r:1 | B4/:1 D5:.5 B4:.5 A4~:2 | B4:.5 A4:.5 F4:.5 E4~\\:2 r:.5`, { v: .62 }).koto(3, `F3:1 B3:1 E4:2 | r:2 A3:1 E4:1 | D3:1 A3:1 r:2 | E3:1 B3:1 E4~:2`, { v: .4 });
    p.koto(8, `r:1 E4:.5 F4:.5 A4:.5 B4~:1.5 | D5:.5 B4:.5 A4:1 F4:.5 E4:1.5 | r:4 | A3:.5 E4:.5 A4:.5 B4:.5 E5~:2 | D5:.5 B4:.5 A4:.5 F4:.5 E4~:2 | r:4`, { v: .56 }).pad(8, 'A2+E3+B3:8@.2 | F3+A3+E4:8@.21 | A2+E3+B3:4@.2 | E3+B3+E4:7@.19', { cut: 900, atk: 3, rel: 4 }).rin(13, 2, 'B5', { v: .25 });
    p.shaku(14, `E5!/:2.5 F5:.5 E5:.5 D5:.5 | B4~:3 r:1 | A4:.5 B4:.5 D5:1 E5~:2 | D5:.5 B4:.5 A4:.5 F4:.5 E4~\\:1.8 r:.2 | r:4 | F4/:1 A4:1 B4~:2 | A4:.5 F4:.5 E4~\\:2.8 r:.2`, { v: .64 }).pad(14, 'A2+E3+C4:4@.24 | F3+A3+E4:4@.24 | D3+A3+F4:4@.24 | E3+B3+E4:8@.22 | F3+A3+B3:4@.22 | E3+B3+E4:6@.2', { cut: 1050, atk: 2.8, rel: 4 });
    p.koto(14, `A2:2 E3:2 | F3:1 A3:1 E4:2 | D3:2 A3:1 F4:1 | E3:1 B3:1 r:2 | E4:.5 F4:.5 A4:.5 B4:.5 A4~:2 | F3:2 B3:2 | E3:1 B3:1 E4:2`, { v: .42 }).drum(14, 'odaiko', '3...|2...|3...|2...', { div: 1, g: .6 });
    p.gliss(21, 1, IN_E, 'E5', 'E3', 2.2, { v: .28 }).koto(22, `E3:1 B3:.5 E4:.5 F4:.5 A4~:1.5 | B4:1 A4:.5 F4:.5 E4:2 | r:4 | D3:1 A3:1 B3:.5 D4:.5 F4:1 | E4*:3@.4 r:1 | r:4 | E2+B2+E3:4 | B3+E4~:4`, { v: .46 });
    p.pad(22, 'A2+E3+B3:8@.17 | F3+A3+E4:4@.18 | D3+A3+B3:4@.18 | E3+B3:15@.17', { cut: 800, atk: 3.5, rel: 4 }).shaku(25, `r:2 B4:1 A4:1 | F4:1 E4~\\:4.5 r:2.5`, { v: .46 }).rin(28, 1, 'E6', { v: .3 }); return p;
  },
  /** 4. Lanternes: dusk and night. Hirajoshi on B, low flute, bells. */
  night() {
    const p = new Piece('night', { bpm: 52, bars: 31, seed: 41, rubato: .035 }), pc = { cut: 720, atk: 3.2, rel: 4.5 };
    p.rin(0, 0, 'B5', { v: .4 }).pad(0, 'B2+F#3+C#4:12@.2 | G2+D3+B3:8@.21 | B2+F#3+D4:8@.21', pc).koto(1, `B2:1 F#3:.5 B3:.5 C#4:.5 D4~:1.5 | r:4 | G3:1 D4:.5 F#4:.5 G4:.5 F#4~:1.5 | D4:.5 C#4:.5 B3:3 | r:4 | F#4:1 G4:.5 F#4:.5 D4:.5 C#4:.5 B3~:1`, { v: .56, g: 1.2 });
    p.shaku(8, `F#4/:2.5 G4:.5 F#4:.5 D4:.5 | C#4~\\:3.2 r:.8 | D4:1 F#4:1 B4~:2 | G4:.5 F#4:.5 D4:.5 C#4:.5 D4~\\:1.8 r:.2 | r:4 | B3/:1 C#4:1 D4:1 F#4:1 | B3~\\:3.6 r:.4`, { v: .46, g: .9 }).pad(8, 'B2+F#3+D4:4 | F#2+C#3+F#3+B3:4 | G2+D3+B3:8 | E3+B3+G3:4 | F#2+C#3+B3:4 | B2+F#3+C#4:7', { v: .25, ...pc, cut: 820 });
    p.koto(8, `B2:1 F#3:1 D4:2 | F#2:1 C#3:1 F#3:2 | G2:1 D3:1 B3:2 | G3:1 D4:1 r:2 | E3:1 B3:1 G4:.5 F#4:.5 D4:1 | F#2:2 C#3:2 | B2:1 F#3:1 C#4:.5 D4:.5 F#4:1`, { v: .4 }).rin(12, 0, 'F#5', { v: .3 }).drum(8, 'odaiko', '2...|....|3...|....|2...|....|2...', { div: 1, g: .6 });
    p.koto(16, `B4:1 C#5:.5 D5:.5 F#5~:2 | G5:.5 F#5:.5 D5:.5 C#5:.5 B4~:2 | r:4 | D5:.5 C#5:.5 B4:.5 G4:.5 F#4~:2 | G4:.5 F#4:.5 D4:.5 C#4:.5 B3:2 | r:4`, { v: .5, g: .85 }).koto(16, `B2:2 F#3:2 | G2:2 D3:2 | E3:1 B3:1 D4:2 | F#2:2 C#3:2 | G2:1 D3:1 B3:2 | F#2:1 C#3:1 F#3:.5 B3:.5 C#4:1`, { v: .4, g: .85 });
    p.pad(16, 'B2+F#3+D4:4 | G2+D3+B3:4 | E3+B3+G3:4 | F#2+C#3+B3:4 | G2+D3+F#3+B3:4 | F#2+C#3+F#3:4 | B2+F#3+C#4:4', { v: .24, ...pc }).rin(18, 2, 'D6', { v: .28 }).rin(21, 0, 'B5', { v: .3 });
    p.shaku(22, `F#4/:1.5 D5:.5 C#5:1 B4:1 | F#4~\\:3.4 r:.6 | G4:.5 F#4:.5 D4:1 C#4:1 B3:1 | B3~\\:3 r:1`, { v: .5 }).koto(23, `G2:1 D3:1 F#3:1 B3:1 | E3:1 B3:1 G3:2 | r:4 | B2:1 F#3:.5 B3:.5 C#4:.5 D4~:1.5 | r:4 | G3:1 D4:.5 F#4:.5 C#4:2 | B2+F#3+B3~:4`, { v: .4 }).pad(23, 'G2+D3+B3:4@.22 | E3+B3+G3:4@.22 | F#2+C#3+F#3:4@.2 | B2+F#3+C#4:8@.2 | G2+D3+B3:4@.19 | B2+F#3+B3:7@.18', pc).rin(29, 2, 'B5', { v: .36 }); return p;
  },
  /** 5. Irori: a lullaby for one koto, close, in a small room. */
  house() {
    const p = new Piece('house', { bpm: 66, bars: 32, seed: 53, rubato: .035, human: .016 }), o = { v: .46, send: .2 }, L = { v: .36, send: .2, g: .9 };
    const bass = `A2:1 E3:.5 A3:.5 C4:1 A3:1 | F3:1 C4:.5 E4:.5 C4:2 | A2:1 E3:.5 A3:.5 B3:1 A3:1 | E3:1 B3:.5 E4:.5 B3:2`;
    p.koto(0, bass, L).koto(4, `E4:1.5 F4:.5 E4:1 C4:1 | B3:.5 C4:.5 E4~:3 | A4:1.5 B4:.5 A4:.5 F4:.5 E4:1 | E4~:4`, o).koto(4, bass, L);
    p.koto(8, `C5:1.5 B4:.5 A4:1 F4:1 | E4:.5 F4:.5 A4~:3 | F4:1 E4:.5 C4:.5 B3:1 C4:1 | A3~:4`, o).koto(8, `A2:1 E3:.5 A3:.5 C4:1 A3:1 | F3:1 C4:.5 F4:.5 C4:2 | E3:1 B3:.5 E4:.5 B3:2 | A2:1 E3:.5 A3:.5 B3:1 C4:1`, L);
    p.koto(12, `r:4 | r:2 E5:.5 C5:.5 B4:1 | A4~:4 | r:2 B4:.5 A4:.5 F4:1 | E4~:4`, { ...o, v: .42 }).koto(12, `F3:1 C4:.5 E4:.5 A4:2 | F3:1 C4:1 r:2 | A2:1 E3:.5 A3:.5 C4:1 E4:1 | D3:1 A3:.5 C4:.5 F4:2 | E3:1 B3:.5 E4:.5 B3:2`, L);
    p.koto(17, `C5:1 E5:1 F5:.5 E5:.5 C5:1 | B4:.5 C5:.5 E5~:3 | A4:.5 B4:.5 C5:1 B4:.5 A4:.5 F4:1 | E4~:4 | F4:.5 A4:.5 B4:1 A4:.5 F4:.5 E4:1 | C4:1 B3:.5 C4:.5 E4:2 | F4:1 E4:.5 C4:.5 B3:1 E3:1 | A3~:4`, { ...o, v: .5 }).koto(17, `A2:1 E3:.5 A3:.5 C4:2 | F3:1 C4:.5 A3:.5 C4:2 | D3:1 A3:.5 D4:.5 F4:2 | A2:1 E3:.5 A3:.5 C4:1 A3:1 | D3:1 A3:.5 D4:.5 A3:2 | F3:1 C4:.5 F3:.5 A3:2 | E3:1 B3:1 E3:2 | A2:1 E3:.5 A3:.5 C4:1 E4:1`, L);
    p.gliss(25, .5, HIRA_A, 'A4', 'A3', 1.2, { v: .26, send: .2 }).koto(26, `E4:1.5 F4:.5 E4:1 C4:1 | B3:.5 C4:.5 E4~:3 | F4:1 E4:.5 C4:.5 B3:2 | A3~:4 | r:2 E4:1 B4:1 | A2+E3+A3+C4+E4:4`, { ...o, v: .4 }).koto(26, `A2:1 E3:.5 A3:.5 C4:2 | F3:1 C4:1 A3:2 | E3:1 B3:1 E4:2 | A2:1 E3:.5 A3:.5 B3:1 C4:1 | F3:1 C4:1 r:2`, { ...L, v: .32 }); return p;
  },
  /** 6. Combat: 132 bpm loop in three stems that the engine layers with the intensity of the fight. */
  combat() {
    const p = new Piece('combat', { bpm: 132, bars: 48, seed: 67, rubato: 0, human: .005, lead: 0, tail: 5 }), x = (s, n) => Array(n).fill(s).join(' | '), Q = { send: .22 }, DR = 'D2+A2+D3:16@.34 | Eb2+Bb2+G3:8@.34 | D2+A2+D3:8@.34';
    // bed: heartbeat drum, drone, dark strings, distant flute cries
    p.pad(0, x(DR, 2) + ' | ' + x('G2+D3+Bb3:8@.36 | Eb2+Bb2+G3:8@.36', 2) + ' | D2+A2+Eb3:16@.36 | D2+A2+D3:16@.34 | ' + x(DR, 2), { cut: 700, atk: 1.2, rel: 1.6, k: 'bed', trem: .25 });
    p.drum(0, 'odaiko', x('6.......3...6...|6...........3.4.', 24), { k: 'bed', g: .62, send: .3 });
    for (const [b, s] of [[6, 'A4!/:4 G4:1 Eb4\\:2 r:1'], [14, 'D5!/:5 Eb5\\:2 r:1'], [24, 'G4!/:3 Bb4:1 A4~\\:3 r:1'], [30, 'Bb4:2 A4:1 G4:1 Eb4~\\:3 r:1'], [38, 'D5!/:6 r:2'], [46, 'A4:2 G4:1 Eb4:1 D4\\:3 r:1']]) p.shaku(b, s, { v: .6, g: .55, send: .95 });
    // drums
    const A = '9..5..7.5...7.5.|9..5..7.5.5.7.7.', B = '9...7.7...9.7...|9...7.7.5.7.9.9.', C = '9.........7.....|9.......5.7.9...', F = '9.5.7.5.9.5.7.7.|9.9.7.7.99997979';
    p.drum(0, 'nagado', [A, A, A, A, B, B, B, F, A, A, B, F, C, C, C, C, A, A, B, B, A, A, A, F].join('|'), Q); p.drum(0, 'odaiko', [C, C, C, C, '9...............|9.......9.......', C, C, '9...............|9...............'].concat(...[C, C, C, F.replace(/[57]/g, '.')], ...[C, C, C, C], ...[C, C, C, C, C, C, C, C]).slice(0, 24).join('|'), { ...Q, g: .95 });
    const s1 = '..3.5.3...3.5.33|..3.5.3...3.5353', s2 = '5.335.335.335.33|5.335.335.335533'; p.drum(0, 'shime', [x('................|................', 4), x(s1, 4), x(s1, 4), x('5...............|........3.3.5...', 4), x(s1, 4), x(s2, 4)].join('|'), { g: .42, pan: .32, ...Q }); p.drum(0, 'ka', [x('....5.......5...|....5.......5.5.', 12), x('5...5...5...5...|5...5...5.5.5.5.', 4), x('....6.......6...|....6..6....6.6.', 8)].join('|'), { g: .7, pan: -.36, ...Q });
    // lead: shamisen riff, koto shimmer
    const R = 'D3:.5@.95 D4:.25 D4:.25 A3:.5 D4:.5 Eb4/:.5 D4:.5 A3:.5 G3:.5', R2 = 'D3:.5@.95 D4:.25 D4:.25 G4:.5 A4:.5 G4:.5 Eb4:.5 D4:1', R3 = 'Eb3:.5@.95 Bb3:.5 Eb4:.25 Eb4:.25 G4:.5 Bb4:.5 A4:.5 G4:.5 Eb4:.5', R4 = 'D3+A3:.5@.95 r:.5 D4:.25 Eb4:.25 D4:.25 A3:.25 G3:.5 A3:.5 D3:1';
    const V = [R, R2, R, R2, R3, R3, R, R4].join('|'), G = ['G3:.5@.95 D4:.5 G4:.5 Bb4:.5 A4:.5 G4:.5 D4:1', 'G3:.5@.95 D4:.25 D4:.25 G4:.5 A4:.5 Bb4~:2', 'Eb3:.5@.95 Bb3:.5 Eb4:.5 G4:.5 Bb4:.5 G4:.5 Eb4:1', 'Eb3:.5@.95 Bb3:.25 Bb3:.25 G4:.5 A4:.5 G4~:2'].join('|');
    p.shami(0, [V, V, G, G, 'D3+A3:4@.9 | r:4 | A4/:1 G4:.5 Eb4:.5 D4~:2 | r:4 | D3+A3:4@.9 | r:4 | D5/:1 A4:.5 G4:.5 A4~:2 | D4*:4@.8', V, [R, R2, R, R2, R3, R3, 'D5:.5 A4:.5 G4:.5 Eb4:.5 D4:.5 A3:.5 G3:.5 Eb3:.5', 'D3+A3+D4:2@1 r:1 A3*:1@.7'].join('|')].join('|'), { v: .78, k: 'lead', g: .8 });
    p.koto(8, 'D5*:4@.5 | r:4 | A4*:4@.5 | r:4 | G4+Bb4*:8@.5 | A4*:8@.5', { g: .5, send: .4, pan: -.35 }).koto(16, 'D5:1 Bb4:1 A4:2 | G4:1 A4:1 Bb4:2 | G5:1 Eb5:1 D5:2 | Bb4:1 A4:1 G4:2 | D5:1 Eb5:1 G5:2 | D5:1 Bb4:1 A4:2 | G4:1 Bb4:1 Eb5:2 | D5*:4@.6', { v: .8, g: .7, pan: -.35 }).koto(40, 'D5:1 A4:1 G4:1 A4:1 | Bb4:1 A4:1 G4:2 | D5:1 A4:1 G4:1 A4:1 | Eb5:1 D5:1 A4:2 | Eb5*:8@.6 | D5*:6@.65 r:2', { v: .8, g: .7, pan: -.35 }); return p;
  },
};
export const STEMS = { bed: ['bed', 'shaku'], drums: ['drums'], lead: ['lead', 'koto'] };
export function renderPiece(n) { const p = PIECES[n](); if (n !== 'combat') { const small = n === 'house'; return { [n]: p.render({ gains: { koto: 1, shaku: .165, pad: .5, bell: .42, drums: .7 }, room: small ? { t60: .85, hi: .4, pre: .008, cut: 5000, seed: 9 } : n === 'night' ? { t60: 3.8, hi: 1.2 } : {}, target: small ? -22 : -20.5 }) }; }
  const room = { t60: 2, hi: .8, pre: .018 }, gains = { shaku: .5, koto: 1.05, bed: .72, drums: .55, lead: 1.75 }, full = p.render({ room, gains, loop: true, gain: 1 }), g = db(-18 - lufs([full.L, full.R])), out = {}; for (const k in STEMS) out['combat_' + k] = p.render({ room, gains, only: STEMS[k], loop: true, gain: g }).limit(db(-6)); const all = new Mix(1); all.L = new Float32Array(full.L.length); all.R = new Float32Array(full.L.length); for (const k in out) all.put(out[k]); out.combat_all = all; return out; }

if (import.meta.url === pathToFileURL(process.argv[1]).href) { fs.mkdirSync(OUT, { recursive: true }); for (const n of process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(PIECES)) { const t = Date.now(), r = renderPiece(n); for (const k in r) { const m = r[k]; wav(OUT + k + '.wav', [m.L, m.R]); console.log(k.padEnd(14), (m.L.length / SR).toFixed(1) + ' s', 'lufs', lufs([m.L, m.R]).toFixed(1), 'peak', toDb(Math.max(peak(m.L), peak(m.R))).toFixed(1), 'dB', Date.now() - t, 'ms'); } } }
