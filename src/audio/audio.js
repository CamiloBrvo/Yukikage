// Sound of the game: wires the events of docs/CONTRACT.md to the mixer, the musician and the ambience.
// G.audio = { update, play(name, { pos, gain, rate }), music: { state, start(name), stop(fade) }, unlock() }. All sounds are made by tools/audio-build.mjs.
import * as THREE from 'three';
import { Mixer } from './mixer.js';
import { Music } from './music.js';
import { Ambience } from './ambience.js';
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, STEP = { snow: 'step_snow', wood: 'step_wood', stone: 'step_stone', tatami: 'step_tatami', tile: 'step_tile', water: 'step_water', straw: 'step_tatami', metal: 'step_tile' };

export function create(G) {
  const M = new Mixer(G), music = new Music(G, M), amb = new Ambience(G, M), ear = new THREE.Vector3(), E = G.events, on = (n, f) => E.on(n, d => { if (M.ctx && M.bank) f(d ?? {}); }), P = () => G.player, mine = who => !who || who === P(), times = {}; let clip = null, drew = -9, sheathing = -9, seen = 0;
  /** at most one `name` every s seconds */
  const calm = (name, s) => { if (M.now - (times[name] ?? -1e9) < s) return false; times[name] = M.now; return true; };
  const play = (name, o) => M.play(name, o), at = d => d.pos ?? d.who?.pos ?? d.enemy?.pos ?? null, posOf = d => mine(d.who) && !d.enemy ? null : at(d);

  // ---- a browser only lets sound start from a gesture
  const wake = () => M.unlock(); for (const e of ['pointerdown', 'keydown', 'touchend']) addEventListener(e, wake, { passive: true, capture: true }); if (navigator.userActivation?.hasBeenActive) wake();
  document.addEventListener('visibilitychange', () => { if (!M.ctx) return; if (document.hidden) { M.ctx.suspend().catch(() => {}); music.cur?.el.pause(); } else { M.ctx.resume().catch(() => {}); music.cur?.el.play().catch(() => {}); } });
  E.on('settings', () => M.volumes()); E.on('state', ({ from, to }) => { M.volumes(); if (to === 'title') music.wait = from === 'loading' ? .4 : 2.5; });

  // ---- moving
  on('step', d => { const w = d.who, me = mine(w), sp = d.speed ?? 2, k = .5 + .5 * clamp(sp / 6), name = STEP[d.surface] ?? 'step_snow', crouch = w?.crouch ? .5 : 1; play(name, { pos: me ? null : d.pos, gain: k * crouch * (me ? 1 : .85), rate: 1.04 - .06 * k, vary: .07 }); if (me && sp > 3 && calm('cloth', .5)) play('cloth', { gain: .5 }); });
  on('jump', () => play('jump')); on('cloth', () => { if (calm('cloth', .25)) play('cloth', { gain: .8 }); }); on('roll', () => play('roll')); on('mantle', () => play('mantle'));
  on('land', d => { const i = d.impact ?? .4, s = STEP[d.surface] ?? 'step_snow'; if (i < .3) { play(s, { gain: 1.25 }); play('cloth', { gain: .6 }); return; } if (d.surface && d.surface !== 'snow') { play(s, { gain: 1.7, rate: .86 }); play(s, { gain: 1, rate: .95, delay: .05 }); if (i > .5) play('land_hard', { gain: .55 + .6 * i }); } else play(i > .5 && !d.soft ? 'land_hard' : 'land_soft', { gain: .7 + .6 * i }); });
  on('climb', d => { if (calm('climb', .1)) play(d.surface === 'snow' ? 'grab_snow' : d.surface === 'stone' || d.surface === 'tile' ? 'grab_stone' : 'grab_wood', { gain: .95 }); }); on('slide', d => { if (d.pos && calm('slide', .2)) play('slide', { gain: .9 }); });
  on('splash', d => { const s = d.size ?? .3; if (s > .4) play('splash_big', { pos: d.pos, gain: .5 + .6 * s, ref: 4 }); else if (calm('splash', .12)) play('splash_small', { pos: d.pos, gain: .35 + 2 * s }); });

  // ---- the blade. The scrape begins before the event (see follow), so that the ring falls exactly on it
  on('draw', d => { if (!mine(d.who)) return play('draw', { pos: at(d), gain: .8, offset: .15 }); if (M.now - drew > 1.2) play('draw', { offset: d.fast ? .2 : .12 }); }); on('sheathe', d => { if (!mine(d.who)) return play('sheathe_click', { pos: at(d) }); if (M.now - sheathing > 2) play('sheathe_slide', { gain: .8 }); play('sheathe_click', { delay: M.now - sheathing > 2 ? .25 : 0 }); });
  on('swing', d => { const p = posOf(d); play(d.heavy ? 'swing_heavy' : 'swing', { pos: p, gain: p ? .9 : 1, rate: 1 + .05 * ((d.n ?? 0) % 3) }); if (!p) { if (Math.random() < (d.heavy ? .8 : .28)) play('grunt', { gain: d.heavy ? .8 : .45 }); } else if (Math.random() < .5) play('grunt', { pos: p, rate: .92, gain: .8 }); music.blow(.05); });
  on('hit', d => { const s = d.surface, k = d.soft ? .45 : 1; if (s === 'flesh') { play(d.heavy ? 'hit_heavy' : 'hit_flesh', { pos: d.pos }); if (d.heavy) play('hit_flesh', { pos: d.pos, gain: .7 }); } else { play(s === 'wood' ? 'hit_wood' : s === 'straw' ? 'hit_straw' : 'hit_metal', { pos: d.pos, gain: k * (d.heavy ? 1.25 : 1), rate: d.heavy ? .92 : 1 }); } if (music.combat) music.blow(d.heavy ? .22 : .13); });
  on('parry', d => { play('parry', { pos: d.pos }); music.blow(.25); }); on('block', d => { play('block', { pos: d.pos, gain: d.heavy ? 1.2 : 1 }); music.blow(.10); }); on('hurt', d => { play('hurt', { gain: .7 + .4 * clamp((d.amount ?? 20) / 40) }); music.blow(.2); });
  on('enemy.alert', d => { music.prepare(); if (calm('alert', 6)) play('alert', { ui: true, gain: .8 }); if (d.enemy?.pos) play('grunt', { pos: d.enemy.pos, rate: .85, gain: 1.1, delay: .1 }); }); on('telegraph', d => { if (calm('tele', .5)) play('thumb', { pos: at(d), gain: d.heavy ? 1.2 : .8 }); }); on('enemy.broken', d => play('grunt', { pos: at(d), rate: .8, gain: 1.2 }));
  on('enemy.death', d => { const p = at(d); if (!d.silent) play('grunt', { pos: p, rate: .74, gain: 1.3 }); play('body_fall', { pos: p, delay: .75, gain: d.silent ? .6 : 1 }); }); on('combat', d => d.on ? music.engage() : music.disengage(!!P()?.dead)); on('death', () => { if (music.combat || music.fight) music.disengage(true); else music.stop(1.5); music.wait = 60; play('body_fall', { delay: .6 }); play('death', { ui: true, delay: .9, vary: 0 }); }); on('respawn', () => { music.wait = Math.min(music.wait, 14); });

  on('tired', d => { if (d.on && calm('tired', 2)) for (let i = 0; i < 3; i++) play('flute_breath', { gain: 1.1 - i * .2, rate: .72, delay: i * .75 }); });
  // ---- things
  on('door', ({ door }) => { const p = door?.center; play('door_slide', { pos: p, ref: 3 }); play('door_knock', { pos: p, ref: 3, delay: .56 }); }); on('lamp', d => { if (d.lamp && calm('lamp', .04)) play(d.on ? 'lamp_on' : 'lamp_off', { pos: d.lamp.pos }); });
  on('bell', d => { const p = d.pos ?? ear, near = G.world?.objects.reduce((b, o) => { if (!/belltower|hall_|shrine|offering|wall_gate/.test(o.name)) return b; const q = o.pos.distanceTo(p); return q < b.q ? { q, o } : b; }, { q: 14 }); if (near?.o && !/belltower/.test(near.o.name)) play('suzu', { pos: p }); else play('bonsho', { pos: p, gain: .5 + .6 * (d.power ?? 1), vary: 0 }); });
  on('pray', d => { play('clap', { pos: d.pos, vary: .02 }); play('clap', { pos: d.pos, delay: .45, vary: .02 }); }); on('pet', d => { amb.purrT = 9; const p = d.cat?.pos ?? d.cat?.position ?? null; play(Math.random() < .5 ? 'trill' : 'meow', { pos: p, gain: .8, delay: .3 }); }); on('meow', d => play('meow', { pos: at(d) ?? d.cat?.pos })); on('sit', d => { play('cloth', { gain: .9, delay: d.on ? .6 : 0 }); if (d.on) play('step_tatami', { delay: 1.2, gain: .9 }); });
  on('birds', d => { play('cloth', { pos: d.pos, rate: 1.5, gain: .9, ref: 7 }); if (d.kind === 'crow') for (let i = 0; i < 2; i++) play('crow', { pos: d.pos, delay: .15 + i * .6, variant: 2 }); else play('bird', { pos: d.pos, variant: 1, delay: .1 }); }); on('koi', d => play('koi', { pos: d.pos })); on('sweep', d => play('sweep', { pos: at(d) }));
  on('hour', ({ h }) => { if (G.state !== 'play' || ![0, 6, 12, 18].includes(h) || !calm('hourbell', 40)) return; if (!amb.places) amb.world(); const b = amb.places.bell?.pos; if (b) for (let i = 0; i < 3; i++) play('bonsho', { pos: { x: b.x, y: b.y + 3, z: b.z }, delay: i * 8.5, gain: .8 - i * .12, vary: 0, ref: 20 }); });
  on('dusk', () => music.nudge(8)); on('dawn', () => music.nudge(8)); on('region', d => { const id = d.region?.id; if (d.region && music.state !== 'combat' && calm('place' + id, 240)) { if (d.first !== false && music.state === 'silence') play('place', { ui: true, delay: .3, vary: 0 }); music.nudge(12); } });
  on('ui', d => { const n = { move: 'ui_tick', select: 'ui_ok', ok: 'ui_ok', back: 'ui_back', map: 'ui_paper', open: 'ui_paper', close: 'ui_paper' }[d.name] ?? 'ui_tick'; play(n, { ui: true, vary: .02 }); }); on('toast', () => play('ui_paper', { ui: true, gain: .7 })); on('talk', d => { if (calm('talk', 1)) play('cloth', { pos: d.npc?.pos, gain: .5 }); }); on('state', ({ from, to }) => { if (to === 'pause') play('ui_paper', { ui: true }); else if (from === 'pause' && to === 'play') play('ui_back', { ui: true, gain: .8 }); });

  /** gestures whose sound starts before their event, read from the running clip */
  function follow(p) {
    const n = p.up?.name ?? p.action?.name ?? null; if (n === clip) return; clip = n; const dr = p.up?.t ?? p.action?.t ?? 0, T = (k, d) => { const e = p.timing?.(n)?.[1]?.[k]; return Math.max(0, (e ?? d) - dr); };
    if (n === 'draw' && !p.armed) { const t = T('drawn', .5); drew = M.now + t; play('thumb', { delay: Math.max(0, t - .4) }); play('draw', { delay: Math.max(0, t - .24), offset: Math.max(0, .24 - t), vary: .02 }); }
    else if (n === 'sheathe' && p.armed) { sheathing = M.now; play('chiburi', { delay: T('chiburi', .15), gain: .6 }); play('sheathe_slide', { delay: Math.max(0, T('sheathed', 1.06) - .40) }); }
    else if (n === 'drink') { const tea = !!p.seat; if (tea) play('tea', { gain: .9, delay: .05 }); else play('splash_small', { gain: .6, delay: .4 }); play('sip', { delay: T('sip', 1.8) }); play(tea ? 'cup' : 'grab_wood', { delay: T('put', 3.95), gain: tea ? 1 : .6 }); }
    else if (n === 'ring') play('creak', { gain: 1.2 }); else if (n === 'finisher' || n === 'hat_tip') play('cloth', { gain: .8 });
  }

  const api = {
    has: name => !!M.meta?.sfx?.[name], play: (name, o) => (M.bank ? M.play(name, o) : null), music, ambience: amb, mixer: M, unlock: () => M.unlock(),
    update(dt) {
      if (!M.ctx || M.ctx.state !== 'running' || !M.meta || !G.world || G.state === 'loading') return; const p = P(), cam = G.camera, inPlay = G.state === 'play' || G.state === 'pause' || G.state === 'dead', room = inPlay ? p?.room ?? null : null;
      if (inPlay && p?.pos) ear.set(p.pos.x, p.pos.y + 1.6, p.pos.z); else ear.copy(cam.position); const doors = room?.obj?.doors ?? []; let gap = 0; for (const d of doors) gap = Math.max(gap, d.open); M.listen({ x: ear.x, y: ear.y, z: ear.z }, cam.matrixWorld.elements, room, room ? Math.round((1 - .62 * gap) * 20) / 20 : 0);
      if (G.state === 'play' && p) follow(p); if (G.state !== 'pause') amb.update(dt, ear, room); music.update(dt); seen++;
    },
  };
  return api;
}
