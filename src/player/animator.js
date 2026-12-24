// Plays the shared clips of anims.glb on any character built on blender/rig.py. Three uses: play() one clip, blend() a phase-locked mix of loops for locomotion, and two layers: 'base' (whole body) and 'upper' (spine and arms over the legs of the base).
import * as THREE from 'three';
const LOWER = /^(root|hips|thigh_|shin_|foot_|toe_)/, SPRUNG = /^(hair|scarf|coat)/;
export class Animator {
  /** root: Object3D that contains the bones; clips: AnimationClip[]; meta: anims.json { name: { duration, loop, speed, events:[{t,name}] } } (t in seconds) */
  constructor(root, clips, meta = {}) {
    this.mixer = new THREE.AnimationMixer(root); this.meta = meta; this.clips = new Map(); this.base = []; this.up = []; this.upperW = 0; this.onEvent = null; this.current = ''; this.upper = '';
    this.add(clips);
  }
  /** more clips for the same skeleton (anims_home, anims_acts, anims_combat ...); names already known are replaced */
  add(clips, meta = null) {
    if (meta) this.meta = { ...this.meta, ...meta };
    for (const c of clips) { const lo = [], hi = []; for (const t of c.tracks) { const b = t.name.split('.')[0]; if (SPRUNG.test(b) || b === 'saya' || /\.scale$/.test(t.name)) continue; (LOWER.test(b) ? lo : hi).push(t); } this.clips.set(c.name, { lo: new THREE.AnimationClip(c.name + '#lo', c.duration, lo), hi: new THREE.AnimationClip(c.name + '#hi', c.duration, hi), dur: c.duration }); }
  }
  has(n) { return this.clips.has(n); }
  duration(n) { return this.clips.get(n)?.dur ?? .5; }
  make(clip) { const a = this.mixer.clipAction(clip); a.setLoop(THREE.LoopRepeat).setEffectiveWeight(0).play(); a.paused = true; return a; }
  /** opts: fade (s), speed, loop (default: meta), layer 'base'|'upper', from (s), restart. Returns false when the clip does not exist. */
  play(name, { fade = .18, speed = 1, loop, layer = 'base', from = 0, restart = false } = {}) {
    const c = this.clips.get(name), L = layer === 'base' ? this.base : this.up; if (!c) { if (this.clips.size && !(this.warned ??= new Set()).has(name)) { this.warned.add(name); console.warn('[anim] no clip', name); } return false; }
    const top = L.at(-1); if (top?.name === name && !restart && top.target) { top.speed = speed; return true; }
    for (const e of L) { e.target = 0; e.fade = fade; } const clone = L.some(e => e.name === name || e.parts?.has(name)), f = k => { const cl = clone ? c[k].clone() : c[k]; return this.make(cl); };
    L.push({ name, t: from, speed, fade, w: fade > 0 && (L.length || layer === 'upper') ? 0 : 1, target: 1, loop: loop ?? this.meta[name]?.loop ?? false, dur: c.dur, clone, lo: layer === 'base' ? f('lo') : null, hi: f('hi'), done: false }); if (layer === 'base') this.current = name; else this.upper = name; return true;
  }
  /**
   * Phase-locked mix of loops on the base layer (locomotion). parts: [{ name, w }] ; rate: cycles per second ; every part shares the same phase 0..1.
   * Call it every frame with the same id to change weights and rate. onStep(foot 0|1, clip) fires on ground contacts (events named 'step*' of anims.json, else phases 0 and .5).
   */
  blend(id, parts, { fade = .2, rate = 1, phase = null } = {}) {
    let e = this.base.at(-1); parts = parts.filter(p => this.clips.has(p.name)); if (!parts.length) return false;
    if (e?.name !== id || !e.target || !e.parts) { const old = this.base.length ? this.base.at(-1) : null, ph = phase ?? (old?.parts ? old.t : 0); for (const o of this.base) { o.target = 0; o.fade = fade; } e = { name: id, t: ph, speed: rate, fade, w: this.base.length ? 0 : 1, target: 1, loop: true, dur: 1, parts: new Map(), done: false }; this.base.push(e); this.current = id; }
    e.speed = rate; for (const p of e.parts.values()) p.w = 0;
    for (const p of parts) { let q = e.parts.get(p.name); if (!q) { const c = this.clips.get(p.name), used = this.base.some(b => b !== e && (b.name === p.name || b.parts?.has(p.name))), f = k => this.make(used ? c[k].clone() : c[k]); q = { name: p.name, dur: c.dur, lo: f('lo'), hi: f('hi'), clone: used }; e.parts.set(p.name, q); } q.w = p.w; }
    return true;
  }
  stopUpper(fade = .2) { for (const e of this.up) { e.target = 0; e.fade = fade; } this.upper = ''; }
  /** the entry on top of a layer: { name, t, dur, done } ; t may be written to scrub (set speed 0) */
  top(layer = 'base') { return (layer === 'base' ? this.base : this.up).at(-1); }
  setSpeed(v, layer = 'base') { const e = this.top(layer); if (e) e.speed = v; }
  update(dt) {
    for (const L of [this.base, this.up]) for (let i = L.length - 1; i >= 0; i--) { const e = L[i], k = e.fade > 0 ? dt / e.fade : 1, t0 = e.t; e.w = e.target ? Math.min(1, e.w + k) : Math.max(0, e.w - k); e.t += dt * e.speed; const top = i === L.length - 1 && e.target;
      if (e.parts && top && this.onStep) { let b = null; for (const p of e.parts.values()) if (!b || p.w > b.w) b = p; const ev = this.meta[b?.name]?.events?.filter(v => /^step|^foot/.test(v.name)), ts = ev?.length ? ev.map(v => v.t / b.dur) : [0, .5]; ts.forEach((x, k) => { if ((x > t0 && x <= e.t) || (e.t >= 1 && x <= e.t - 1)) this.onStep(k & 1, b.name); }); }
      if (top && !e.done) for (const ev of this.meta[e.name]?.events ?? []) if ((ev.t > t0 && ev.t <= e.t) || (e.loop && e.t > e.dur && ev.t <= e.t - e.dur) || (t0 === 0 && ev.t === 0)) this.onEvent?.(ev.name, e.name, ev);
      if (e.loop) e.t = ((e.t % e.dur) + e.dur) % e.dur; else if (e.t >= e.dur) { e.t = e.dur - 1e-4; if (!e.done) { e.done = true; if (top) this.onDone?.(e.name, L === this.up ? 'upper' : 'base'); } }
      if (!e.target && e.w <= 0) { for (const p of e.parts?.values() ?? []) for (const a of [p.lo, p.hi]) { a.stop(); if (p.clone) this.mixer.uncacheClip(a.getClip()); } for (const a of [e.lo, e.hi]) if (a) { a.stop(); if (e.clone) this.mixer.uncacheClip(a.getClip()); } L.splice(i, 1); } }
    const ease = w => w * w * (3 - 2 * w), sum = L => L.reduce((s, e) => s + ease(e.w), 0), sb = sum(this.base) || 1, su = sum(this.up), up = Math.min(1, su); this.upperW = up;
    for (const e of this.base) { const w = ease(e.w) / sb; if (e.parts) { let sw = 0; for (const p of e.parts.values()) sw += p.w; for (const p of e.parts.values()) { const k = w * p.w / (sw || 1); p.lo.time = p.hi.time = e.t * p.dur; p.lo.setEffectiveWeight(k); p.hi.setEffectiveWeight(k * (1 - up)); } continue; } e.lo.time = e.hi.time = e.t; e.lo.setEffectiveWeight(w); e.hi.setEffectiveWeight(w * (1 - up)); } for (const e of this.up) { e.hi.time = e.t; e.hi.setEffectiveWeight(ease(e.w) / Math.max(1, su)); }
    this.mixer.update(0); this.after?.(dt);
  }
}
