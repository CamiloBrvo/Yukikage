// The instruments: koto, shamisen (waveguide strings), shakuhachi, soft strings, taiko family, bells. All return mono Float32Array at SR.
import { SR, TAU, rng, clamp, lerp, smooth, db, buf, Biquad, SVF, filt, mul, add, modal, norm, satur, curve, wander, fades } from './audio-dsp.mjs';
const N0 = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
export const midi = n => { const m = /^([A-G])([b#]?)(-?\d)$/.exec(n); if (!m) throw Error('note ' + n); return N0[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + (+m[3] + 1) * 12; };
export const hz = n => 440 * 2 ** (((typeof n === 'number' ? n : midi(n)) - 69) / 12);

/**
 * One plucked string as a tuned waveguide: exact fractional delay (4-point Lagrange), a one-pole loss filter solved from two decay times, dispersion, two polarisations.
 * o: f, dur, t60 (fundamental), t4k (at 4 kHz), pos (pluck point 0..5), hard (excitation cutoff Hz), bend(t) in cents, buzz (sawari 0..1), noise
 */
export function string(o) {
  const { f, dur, t60 = 4, t4k = .5, pos = .12, hard = 2400, bend = null, buzz = 0, noise = .12, stiff = .12, seed = 1, damp = 0 } = o, r = rng(seed + 77), out = buf(dur), n = out.length, w4 = TAU * 4000 / SR;
  for (const [cents, tk, lv] of [[-.35, .55, .72], [.45, 1.25, .30]]) {
    const f0 = f * 2 ** (cents / 1200), g = 10 ** (-3 / (f0 * t60 * tk)), want = clamp(10 ** (-3 / (f0 * t4k * tk)) / g, .02, .9999); let a = 0, b = .995; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; (1 - m) / Math.sqrt(1 - 2 * m * Math.cos(w4) + m * m) > want ? a = m : b = m; }
    const k = a, w0 = TAU * f0 / SR, pLoss = Math.atan2(k * Math.sin(w0), 1 - k * Math.cos(w0)) / w0, c = -stiff, pAp = apDelay(c, w0), gain = Math.min(.99999, g * Math.sqrt(1 - 2 * k * Math.cos(w0) + k * k) / (1 - k)), per = SR / f0;
    // excitation: short displacement pulse and its reflection from the bridge, softened by the plectrum, with a breath of scratch
    const M = Math.ceil(per * 2 + SR * .012), ex = new Float32Array(Math.min(n, M)), wd = Math.max(3, SR / hard * .9), sh = pos * per; for (let i = 0; i < ex.length; i++) { const h = x => x > 0 && x < wd ? .5 - .5 * Math.cos(TAU * x / wd) : 0; ex[i] = h(i) - .85 * h(i - sh) + r.w() * noise * Math.exp(-i / (SR * .0025)) * .5; } filt(ex, 'lp', hard, .6);
    const S = 1 << Math.ceil(Math.log2(per * 1.3 + 16)), line = new Float32Array(S), mask = S - 1; let lp = 0, ax = 0, ay = 0, D = per - pLoss - pAp, dg = 1;
    for (let i = 0; i < n; i++) {
      if (bend && (i & 15) === 0) D = per * 2 ** (-bend(i / SR) / 1200) - pLoss - pAp; if (damp && i / SR > damp) dg = .985;
      let d = D; if (buzz) { const v = line[(i - 1) & mask]; if (v > 0) d -= Math.min(.8, v * buzz * 3); }
      const di = Math.floor(d) - 1, u = d - di, q = i - di, y0 = line[q & mask], y1 = line[(q - 1) & mask], y2 = line[(q - 2) & mask], y3 = line[(q - 3) & mask];
      const x = y0 * (u - 1) * (u - 2) * (u - 3) / -6 + y1 * u * (u - 2) * (u - 3) / 2 + y2 * u * (u - 1) * (u - 3) / -2 + y3 * u * (u - 1) * (u - 2) / 6;
      lp = x * (1 - k) + lp * k; const s = lp, y = c * s + ax - c * ay; ax = s; ay = y; const v = y * gain * dg + (i < ex.length ? ex[i] : 0); line[i & mask] = v; out[i] += v * lv;
    }
  }
  let lp = 0; const kk = 1 - Math.exp(-TAU * 1100 / SR); for (let i = 0; i < n; i++) { lp += (out[i] - lp) * kk; out[i] = lp * 1.5 + out[i] * .36; }   // bridge: velocity to force, gentle tilt
  filt(out, 'hp', 45, .7); return fades(out, .0004, .06);
}
/** phase delay in samples of the allpass (c + z^-1)/(1 + c z^-1) at w */
const apDelay = (c, w) => { const nr = c + Math.cos(w), ni = -Math.sin(w), dr = 1 + c * Math.cos(w), di = -c * Math.sin(w); return -(Math.atan2(ni, nr) - Math.atan2(di, dr)) / w; };

/** soundboard: a few broad modes added to the direct sound, run once over the whole track */
const BODY = { koto: [[96, 5, .5], [148, 7, .8], [214, 8, .7], [305, 8, .55], [438, 9, .5], [610, 9, .4], [905, 8, .35], [1380, 7, .3], [2300, 5, .25]], shami: [[205, 5, .9], [390, 6, 1.0], [560, 7, .8], [830, 7, .8], [1240, 6, .7], [1900, 5, .5], [3100, 4, .35]] };
export function body(b, kind, wet = .5) { const src = Float32Array.from(b); for (let i = 0; i < b.length; i++) b[i] *= 1 - wet * .35; for (const [f, q, g] of BODY[kind]) { const k = new Biquad('bp', f, q); for (let i = 0; i < b.length; i++) b[i] += k.p(src[i]) * g * wet; } return b; }

/** koto note. art: '' | '~' slow vibrato after the pluck | '/' pressed up from a semitone below | '\\' pulled down then released | '^' pushed a tone up afterwards */
export function koto(f, v = .7, art = '', seed = 1, ring = 1, cut = 9) {
  const r = rng(seed), t60 = clamp(6.6 * (220 / f) ** .55, 1.5, 9) * ring, d = Math.min(cut, t60 * .95), vb = r.r(4.6, 5.6), ph = r() * 6; let bend = null;
  if (art.includes('~')) bend = t => 11 * smooth(.25, .8, t) * Math.sin(TAU * vb * t + ph) * Math.exp(-t * .55) + 3 * Math.exp(-t * 40);
  if (art.includes('/')) bend = t => -100 + 100 * smooth(.10, .30, t) + 9 * smooth(.5, .9, t) * Math.sin(TAU * vb * t) * Math.exp(-t * .8);
  if (art.includes('\\')) bend = t => -70 * smooth(.32, .46, t) * (1 - smooth(.6, .85, t));
  if (art.includes('^')) bend = t => 200 * smooth(.35, .55, t);
  const b = string({ f, dur: d, t60, t4k: lerp(.34, .62, v), pos: r.r(.085, .13), hard: lerp(1700, 5600, v ** 1.2), bend, noise: .10 + .06 * v, stiff: .06, seed }), a = .5 * v ** 1.25 * (f > 500 ? (500 / f) ** .15 : 1);
  const p = peakOf(b); mul(b, a / p); add(b, modal(.09, [[172 * r.r(.96, 1.04), .05, .05 * v], [330, .035, .03 * v]]), 0, .55); return b;
}
const peakOf = b => { let m = 1e-9; for (let i = 0; i < b.length; i++) m = Math.max(m, Math.abs(b[i])); return m; };
/** shamisen: skin body, dry decay, hard bachi, buzzing low string */
export function shamisen(f, v = .8, art = '', seed = 1, len = 1.6) {
  const r = rng(seed + 9), t60 = clamp(2.1 * (200 / f) ** .5, .7, 2.6), vb = r.r(5, 6); let bend = null; if (art.includes('~')) bend = t => 16 * smooth(.08, .3, t) * Math.sin(TAU * vb * t) * Math.exp(-t); if (art.includes('/')) bend = t => -200 + 200 * smooth(.04, .13, t); if (art.includes('\\')) bend = t => -220 * smooth(.16, .34, t);
  const b = string({ f, dur: Math.min(len, t60), t60, t4k: .24 + .12 * v, pos: r.r(.045, .075), hard: lerp(2300, 5200, v), bend, buzz: f < 260 ? .22 : .1, noise: .28, stiff: .05, seed, damp: art.includes('.') ? .09 : 0 }); mul(b, .5 * v ** 1.2 / peakOf(b));
  const sk = modal(.16, [[228 * r.r(.97, 1.03), .10, .5], [402, .07, .4], [655, .05, .28], [1010, .03, .2]], { drop: .12, dropT: .012 }), nb = buf(.03); for (let i = 0; i < nb.length; i++) nb[i] = r.w() * Math.exp(-i / (SR * .003)); filt(nb, 'bp', 2100, .7); add(b, sk, 0, .20 * v * v); add(b, nb, 0, .28 * v * v); return b;
}

/**
 * Shakuhachi phrase in one breath. notes: [{ f, t, d, v, art }] with t relative to the phrase; art: '/' scoop, '~' vibrato, '\\' fall at the end, '!' breathy attack.
 * Additive tone whose brightness follows the pressure, plus breath noise resonating in the pipe.
 */
export function shaku(notes, seed = 1) {
  const r = rng(seed + 500), end = notes.at(-1).t + notes.at(-1).d, b = buf(end + .5), n = b.length, jit = wander(r, 5), slow = wander(r, .9), vb = r.r(4.3, 4.9), nz = [new SVF(), new SVF(), new SVF()], air = new Biquad('bp', 3200, .5); let ph = 0, vp = 0, ni = 0, amp = 0, br = 0, cents = 0; const H = [1, .36, .20, .075, .05, .022, .012];
  for (let i = 0; i < n; i++) {
    const t = i / SR; while (ni < notes.length - 1 && t >= notes[ni + 1].t) ni++; const o = notes[ni], u = t - o.t, A = o.art || '', first = ni === 0, prev = notes[ni - 1], last = ni === notes.length - 1, sung = u < o.d;
    if ((i & 7) === 0) { let c = 0; if (A.includes('/')) c -= (first ? 130 : 90) * (1 - smooth(0, first ? .26 : .18, u)); else if (first) c -= 28 * (1 - smooth(0, .12, u)); if (prev && !A.includes('/')) c += clamp(1200 * Math.log2(prev.f / o.f), -260, 260) * (1 - smooth(0, .055, u)); if (A.includes('\\')) c -= 110 * smooth(o.d - .38, o.d + .1, u);
      const vd = A.includes('~') ? smooth(.45, 1.5, u) : smooth(1.1, 2.6, u) * .4; vp += TAU * (vb + .7 * smooth(.5, 2.5, u)) * 8 / SR; cents = c + 19 * vd * Math.sin(vp) + 4 * jit(t) + 5 * slow(t);
      const at = first ? .16 : .06, sw = o.d > 1.4 ? .86 + .20 * Math.sin(Math.PI * clamp(u / o.d) ** .8) : 1; let e = o.v * sw * (1 + .13 * vd * Math.sin(vp + .6)) * (first ? smooth(0, at, u) : lerp(.55, 1, smooth(0, at, u))); if (last) e *= 1 - smooth(o.d - Math.min(.5, o.d * .35), o.d + .12, u); if (!sung && !last) e *= .6;
      const ke = .0018 * 8; amp += (e - amp) * ke * 1.6; br = .55 * amp + (first ? .42 * o.v * Math.exp(-u / .07) * smooth(0, .015, u) * (A.includes('!') ? 2.4 : 1) : .10 * o.v * Math.exp(-u / .05)); }
    const f = o.f * 2 ** (cents / 1200); ph += TAU * f / SR; if (ph > 1e4) ph -= Math.floor(ph / TAU) * TAU; const br2 = clamp(amp * 1.25, .12, 1.15); let s = 0, tilt = 1; for (let k = 0; k < H.length; k++) { if (f * (k + 1) > 9000) break; s += Math.sin(ph * (k + 1) + k * .7) * H[k] * tilt; tilt *= br2 * .95; }
    const w = r.w(), z = nz[0].p(w, f, 9).bp * 1.5 + nz[1].p(w, f * 2, 8).bp * .8 + nz[2].p(w, f * 3, 7).bp * .45 + air.p(w) * .10; b[i] = s * amp * (1 + .03 * jit(t * 3)) * .5 + z * br * .19;
  }
  filt(b, 'hp', f0lo(notes) * .6, .7); filt(b, 'peak', 1250, 1.1, 2.5); filt(b, 'lp', 7200, .6); return fades(b, .004, .08);
}
const f0lo = ns => Math.min(...ns.map(n => n.f));

/** warm bowed ensemble for one chord: returns { L, R } */
export function strings(fs, dur, { v = .3, atk = 2.2, rel = 3, cut = 1100, seed = 1, trem = 0 } = {}) {
  const r = rng(seed + 900), n = Math.ceil((dur + rel) * SR), out = [new Float32Array(n), new Float32Array(n)], blep = (p, d) => p < d ? (p /= d, p + p - p * p - 1) : p > 1 - d ? (p = (p - 1) / d, p * p + p + p + 1) : 0;
  for (const f of fs) for (let k = 0; k < 6; k++) { const o = out[k & 1], w = wander(r, 1.3), det = (k - 2.5) * 2.6 + r.w() * 1.5; let p = r(), d = f / SR; const g = .16 / Math.sqrt(fs.length) * (f < 100 ? .9 : 1); for (let i = 0; i < n; i++) { if ((i & 63) === 0) d = f * 2 ** ((det + 5 * w(i / SR)) / 1200) / SR; p += d; if (p >= 1) p -= 1; o[i] += (2 * p - 1 - blep(p, d)) * g; } }
  const cw = wander(r, .5); for (const o of out) { const a = new SVF(), b = new SVF(); for (let i = 0; i < n; i++) { const t = i / SR, e = smooth(0, atk, t) * (1 - smooth(dur, dur + rel, t)), fc = cut * (.45 + .55 * e) * (1 + .15 * cw(t)); o[i] = b.p(a.p(o[i], fc, .6).lp, fc * 1.4, .55).lp * e * v * (trem ? 1 - trem * (.5 + .5 * Math.sin(TAU * 7.3 * t)) : 1); } filt(o, 'hp', 70, .6); } return { L: out[0], R: out[1] };
}

const MEM = [[1, 1, 1], [1.594, .62, .55], [2.136, .45, .38], [2.296, .40, .25], [2.653, .33, .2], [2.918, .28, .14], [3.60, .2, .1]];
/** drums. kind: odaiko (deep), nagado, shime (tight), ka (rim) */
export function taiko(kind, v = .8, seed = 1) {
  const r = rng(seed + 40), P = { odaiko: [50, 1.5, 2.2, .30, 420], nagado: [82, .85, 1.3, .26, 750], shime: [335, .22, .4, .10, 2300] }[kind];
  if (kind === 'ka') { const b = modal(.2, [[820, .07, .6], [1290, .05, .5], [1930, .035, .35], [2750, .025, .2]].map(([f, t, a]) => [f * r.r(.98, 1.02), t, a]), { r }); const n = buf(.02); for (let i = 0; i < n.length; i++) n[i] = r.w() * Math.exp(-i / 60); filt(n, 'bp', 2400, .8); add(b, n, 0, .5); return mul(norm(b, 1), .32 * v); }
  const [f, t60, len, drop, nf] = P, k = r.r(.985, 1.015), b = modal(len, MEM.map(([m, t, a], i) => [f * m * k, t60 * t * r.r(.9, 1.1), a * (i ? v : 1) * r.r(.8, 1.1)]), { drop: drop * v, dropT: kind === 'shime' ? .008 : .028, atk: kind === 'shime' ? .0004 : .0012 });
  const n = buf(.12); for (let i = 0; i < n.length; i++) n[i] = r.w() * Math.exp(-i / (SR * (kind === 'shime' ? .006 : .011))); filt(n, 'lp', nf * (1 + v), .7); filt(n, 'hp', nf * .35, .7); add(b, n, 0, (kind === 'shime' ? .5 : .85) * v); if (kind !== 'shime') { filt(b, 'peak', f * 4.1, 1.5, 3); satur(norm(b, 1), 1.25); } return mul(norm(fades(b, .0003, .1), 1), .62 * v ** 1.3);
}
/** small resting bell (rin) or bowl: pure, slow beating */
export const rin = (f, v = .5, len = 7, seed = 1) => { const r = rng(seed + 60), b = modal(len, [[1, 1, 1], [1.0016, .9, .6], [2.76, .5, .32], [2.766, .48, .2], [5.18, .25, .13], [8.1, .12, .05]].map(([m, t, a]) => [f * m, len * .92 * t, a]), { r, atk: .0025 }); return mul(fades(norm(b, 1), .001, .3), .3 * v); };
/** temple bell: hum, strike note and slow wave (uchi-nari) */
export const bonsho = (len = 14, v = 1, seed = 1, f = 98) => { const r = rng(seed + 70), P = [[.5, 1, .42], [.503, 1, .3], [1, .75, .9], [1.0042, .72, .6], [1.21, .42, .42], [1.52, .35, .3], [2.02, .30, .42], [2.61, .22, .3], [3.29, .16, .22], [4.1, .11, .16], [5.3, .08, .12], [6.9, .05, .08]]; const b = modal(len, P.map(([m, t, a]) => [f * m * r.r(.999, 1.001), len * .95 * t, a * r.r(.85, 1.1)]), { r, atk: .004 }), k = modal(.25, [[70, .15, .7], [160, .09, .4]], { drop: .4, dropT: .02 }), n = buf(.05); for (let i = 0; i < n.length; i++) n[i] = r.w() * Math.exp(-i / 500); filt(n, 'lp', 900, .7); add(b, k, 0, .6); add(b, n, 0, .5); return mul(norm(fades(b, .001, 1.2), 1), v); };
