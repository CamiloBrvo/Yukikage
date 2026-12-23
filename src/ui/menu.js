// Title, pause, settings, controls and map: one column on the left, driven by mouse, keyboard or gamepad.
import { LABEL } from '../core/quality.js';
import { CONTROLS, key, layoutReady } from './keys.js';
import { WEATHER, hour } from './texts.js';
import { Sheet, onSheet } from './map.js';
const ARROW = d => `<svg viewBox="0 0 10 14" aria-hidden="true"><path d="${d}"/></svg>`, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
/** the arc of the day with the sun or the moon on it */
export function dial(h, w = 120, H = 46) { const day = h > 6.3 && h < 18, t = day ? (h - 6.3) / 11.7 : ((h - 18 + 24) % 24) / 12.3, a = Math.PI * (1 - t), x = w / 2 + Math.cos(a) * w * .45, y = H - Math.sin(a) * H * .82, r = H * .15; return `<svg viewBox="0 0 ${w} ${H + 2}" aria-hidden="true"><path class="arc" d="M${w * .05} ${H}A${w * .45} ${H * .82} 0 0 1 ${w * .95} ${H}"/><path class="hz" d="M0 ${H}H${w}"/>${day ? `<circle class="sun" cx="${x}" cy="${y}" r="${r}"/>` : `<path class="moon" transform="translate(${x} ${y}) rotate(-24)" d="M0 ${-r}A${r} ${r} 0 1 1 0 ${r}A${r * 1.25} ${r * 1.25} 0 0 0 0 ${-r}Z"/>`}</svg>`; }

export class Menu {
  constructor(ui) {
    const { G, root } = ui; this.ui = ui; this.G = G; this.root = root; this.panels = {}; this.panel = null; this.trail = []; this.pad = {}; this.sheet = new Sheet(G);
    const panel = (name, html, label) => { const p = document.createElement('section'); p.className = `panel p-${name}`; p.setAttribute('aria-label', label); p.innerHTML = html; root.append(p); this.panels[name] = p; return p; }, item = ([id, text]) => `<li><button type="button" data-do="${id}">${text}</button></li>`;
    panel('title', '<ul class="menu"></ul>', 'Menu'); this.item = item;
    panel('pause', `<h2>Pause</h2><div class="now"></div><ul class="menu">${[['resume', 'Reprendre'], ['map', 'Carte'], ['settings', 'Réglages'], ['controls', 'Commandes'], ['quit', 'Retour au titre']].map(item).join('')}</ul>`, 'Pause');
    panel('settings', `<h2>Réglages</h2><div class="rows"></div><ul class="menu back">${item(['back', 'Retour'])}</ul>`, 'Réglages'); panel('controls', `<h2>Commandes</h2><div class="keys"></div><ul class="menu back">${item(['back', 'Retour'])}</ul>`, 'Commandes');
    panel('map', '<div class="paper"><div class="spots"></div><svg class="here" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 1.5l6.6 19L12 16.6 5.4 20.5z"/></svg><div class="north"><svg viewBox="0 0 12 18" aria-hidden="true"><path d="M6 0l5 18-5-4-5 4z"/></svg>N</div><p class="hintline"></p></div>', 'Carte de la vallée').querySelector('.paper').prepend(this.sheet.canvas);
    this.settings(); layoutReady.then(() => this.controls()); this.controls();
    root.addEventListener('click', e => { const b = e.target.closest('[data-do]'); if (b) this.act(b.dataset.do, b); }); root.addEventListener('pointermove', e => { const f = e.target.closest('.panel.on button[data-do], .row'); if (f && f !== document.activeElement && (e.movementX || e.movementY)) f.focus({ preventScroll: true }); });
    addEventListener('keydown', e => this.keydown(e));
  }
  // ------------------------------------------------------------------ settings
  settings() {
    const { G } = this, S = G.settings, box = this.panels.settings.querySelector('.rows'); S.dayMinutes ??= 24; S.weather ??= 'auto'; const pc = v => `${Math.round(v * 100)}\u00a0%`, save = () => G.saveSettings(), row = (label, o) => { const r = document.createElement('div'); r.className = 'row'; r.tabIndex = 0; r.setAttribute('role', 'slider'); r.setAttribute('aria-label', label); r.innerHTML = `<span>${label}</span><div class="v">${o.list ? `<div class="pick"><button type="button" tabindex="-1" aria-label="Précédent">${ARROW('M8 1L2 7l6 6')}</button><span></span><button type="button" tabindex="-1" aria-label="Suivant">${ARROW('M2 1l6 6-6 6')}</button></div>` : '<div class="track"><i></i><b></b></div><output></output>'}</div>`; box.append(r);
      if (o.list) { const at = () => Math.max(0, o.list.findIndex(l => l[0] === o.get())), show = () => { const t = o.list[at()][1]; r.querySelector('span:not(:first-child), .pick span').textContent = t; r.setAttribute('aria-valuetext', t); }; r.nudge = d => { o.set(o.list[(at() + d + o.list.length) % o.list.length][0]); save(); show(); }; r.show = show; const [a, b] = r.querySelectorAll('button'); a.onclick = e => { e.stopPropagation(); r.nudge(-1); }; b.onclick = e => { e.stopPropagation(); r.nudge(1); }; r.onclick = () => r.nudge(1); }
      else { const t = r.querySelector('.track'), show = () => { const v = o.get(); r.style.setProperty('--k', (v - o.min) / (o.max - o.min)); r.querySelector('output').textContent = o.text(v); r.setAttribute('aria-valuetext', o.text(v)); r.setAttribute('aria-valuenow', v.toFixed(2)); }; r.setAttribute('aria-valuemin', o.min); r.setAttribute('aria-valuemax', o.max); const put = v => { o.set(o.wrap ? (v + o.max) % o.max : clamp(Math.round(v / o.step) * o.step, o.min, o.max)); show(); }; r.nudge = d => { put(o.get() + d * o.step); save(); }; r.show = show; const drag = e => { const b = t.getBoundingClientRect(); put(o.min + clamp((e.clientX - b.left) / b.width, 0, o.wrap ? .9999 : 1) * (o.max - o.min)); }; t.onpointerdown = e => { t.setPointerCapture(e.pointerId); drag(e); t.onpointermove = drag; }; t.onpointerup = t.onpointercancel = () => { t.onpointermove = null; save(); }; } return r; };
    const plain = (k, o) => ({ get: () => S[k], set: v => { S[k] = v; }, ...o });
    row('Qualité', plain('quality', { list: [['auto', 'Automatique'], ...Object.entries(LABEL)] })); row('Musique', plain('music', { min: 0, max: 1, step: .05, text: pc })); row('Effets', plain('sfx', { min: 0, max: 1, step: .05, text: pc })); row('Sensibilité', plain('sensitivity', { min: .2, max: 2.5, step: .1, text: v => v.toFixed(1).replace('.', ',') })); row('Axe vertical', plain('invertY', { list: [[false, 'Normal'], [true, 'Inversé']] }));
    row('Durée du jour', plain('dayMinutes', { list: [[12, '12 minutes'], [24, '24 minutes'], [48, '48 minutes'], [90, '1 h 30']] })); row('Météo', { list: [['auto', 'Automatique'], ...Object.entries(WEATHER)], get: () => S.weather, set: v => { S.weather = v; if (v !== 'auto') G.weather?.force(v, true); else if (G.weather) G.weather.timer = 60; } }); row('Heure', { min: 0, max: 24, step: .25, wrap: true, text: hour, get: () => G.sky?.hours ?? 12, set: h => G.sky?.setHours(h) });
    this.rows = [...box.children];
  }
  controls() { const cell = p => CONTROLS.map(([a, t]) => `<span>${t}</span><span>${key(a, 0)}</span><span>${key(a, 1)}</span>`).join(''); this.panels.controls.querySelector('.keys').innerHTML = `<span class="head">Action</span><span class="head">Clavier et souris</span><span class="head">Manette</span>${cell()}`; }
  // ------------------------------------------------------------------ panels
  titleItems() { const c = this.ui.save.exists; this.panels.title.firstChild.innerHTML = (c ? [['continue', 'Continuer'], ['fresh', 'Nouveau voyage']] : [['fresh', 'Commencer']]).concat([['settings', 'Réglages'], ['controls', 'Commandes']]).map(this.item).join(''); }
  open(name, back = false) {
    if (name === this.panel) return; if (this.panel && !back) this.trail.push([this.panel, document.activeElement?.dataset?.do]); if (this.panel) this.panels[this.panel].classList.remove('on'); this.panel = name; this.root.dataset.panel = name ?? ''; if (!name) { this.trail = []; document.activeElement?.blur?.(); return; }
    if (name === 'title') this.titleItems(); if (name === 'settings') this.rows.forEach(r => r.show()); if (name === 'pause') this.now(); if (name === 'map') this.map(); const p = this.panels[name]; p.classList.add('on'); this.focus(this.focusables()[0]);
  }
  back() { const l = this.trail.pop(); if (!l) return this.panel === 'pause' || this.panel === 'map' ? this.ui.resume() : null; this.open(l[0], true); const f = this.panels[l[0]].querySelector(`[data-do=${l[1]}]`); if (f) this.focus(f); }
  focus(f) { f?.focus({ preventScroll: true }); }
  focusables() { return this.panel ? [...this.panels[this.panel].querySelectorAll('.row, button[data-do]')] : []; }
  now() { const G = this.G; if (G.sky) this.panels.pause.querySelector('.now').innerHTML = `${dial(G.sky.hours, 72, 34)}<span>${hour(G.sky.hours)}, ${(WEATHER[G.weather?.name] ?? 'Ciel clair').toLowerCase()}</span>`; }
  map() {
    this.sheet.draw(this.ui.save); const p = this.panels.map, P = this.G.player, at = (e, x, z) => { e.style.left = onSheet(x) * 100 + '%'; e.style.top = onSheet(z) * 100 + '%'; }, box = p.querySelector('.spots'); box.innerHTML = ''; const NUDGE = { pavillon: [0, 13], lac: [40, -30], rive: [52, -4], village: [-60, -8], pagode: [0, 25], ferme: [0, 18], cimes: [6, -15], torii: [-4, 20], sanctuaire: [0, 14], bambous: [-20, 14], dojo: [6, 15], jardin: [2, 20], camp: [0, 18] };
    for (const r of this.G.world.layout.regions ?? []) if (this.ui.save.has('seen', r.id)) { const e = document.createElement('span'), n = NUDGE[r.id] ?? [0, 0]; e.className = 'place'; e.textContent = r.name; at(e, r.x + n[0], r.z + n[1]); box.append(e); }
    const h = p.querySelector('.here'); at(h, clamp(P.pos.x, -215, 215), clamp(P.pos.z, -215, 215)); h.style.transform = `rotate(${180 - P.yaw * 180 / Math.PI}deg)`; p.querySelector('.hintline').innerHTML = `${key('map', this.G.input.usingPad)}Replier la carte`;
  }
  act(id, b) {
    const { ui } = this; this.G.events.emit('ui', { name: 'select' });
    if (id === 'settings' || id === 'controls' || id === 'map') this.open(id); else if (id === 'back') this.back(); else if (id === 'resume') ui.resume(); else if (id === 'quit') ui.quit(); else if (id === 'continue') ui.begin(false);
    else if (id === 'fresh') { if (ui.save.exists && !b.dataset.sure) { b.dataset.sure = 1; b.textContent = 'Effacer l’ancien voyage\u00a0?'; b.onblur = () => { b.textContent = 'Nouveau voyage'; delete b.dataset.sure; b.onblur = null; }; } else ui.begin(true); }
  }
  // ------------------------------------------------------------------ keyboard and gamepad
  move(d) { const f = this.focusables(); if (!f.length) return; const i = f.indexOf(document.activeElement); this.focus(f[i < 0 ? 0 : (i + d + f.length) % f.length]); this.G.events.emit('ui', { name: 'move' }); }
  side(d) { document.activeElement?.nudge?.(d); }
  keydown(e) {
    const { G, ui } = this, c = e.code; if (e.metaKey || e.ctrlKey && c !== 'ControlLeft' || e.altKey) return; if (e.key?.toLowerCase() === 'm' && !e.repeat) { if (G.state === 'play') return ui.openMap(); if (this.panel === 'map') return ui.resume(true); }
    if (!this.panel || ui.dipping) return; const eat = () => { e.preventDefault(); G.input.pressed.clear(); };
    if (c === 'ArrowDown' || c === 'KeyS' || (c === 'Tab' && !e.shiftKey)) { eat(); this.move(1); } else if (c === 'ArrowUp' || c === 'KeyW' || c === 'Tab') { eat(); this.move(-1); } else if (c === 'ArrowLeft' || c === 'KeyA') { eat(); this.side(-1); } else if (c === 'ArrowRight' || c === 'KeyD') { eat(); this.side(1); }
    else if (e.repeat) return; else if (c === 'Escape' || c === 'KeyP' || c === 'Backspace') { eat(); this.back(); } else if (c === 'Enter' || c === 'Space' || c === 'KeyE') { eat(); const a = document.activeElement; if (a?.nudge) a.nudge(1); else if (a?.dataset?.do) a.click(); else if (this.panel === 'map') this.back(); }
  }
  update(dt) {
    const g = navigator.getGamepads?.().find(p => p?.connected); if (!g) return; const b = i => !!g.buttons[i]?.pressed, y = g.axes[1] ?? 0, x = g.axes[0] ?? 0, now = { up: b(12) || y < -.55, down: b(13) || y > .55, left: b(14) || x < -.55, right: b(15) || x > .55, ok: b(0), no: b(1), start: b(9), map: b(13) }, was = this.pad, hit = k => now[k] && !was[k]; this.pad = now; this.rep = now.up || now.down || now.left || now.right ? (this.rep ?? 0) + dt : 0; let again = false; if (this.rep > .42) { again = true; this.rep = .3; }
    if (!this.panel) { if (hit('map') && this.G.state === 'play') this.ui.openMap(); return; } if (this.fresh !== this.panel) { this.fresh = this.panel; return; } if (this.ui.dipping) return;
    if (this.panel === 'map') { if (hit('map') || hit('no') || hit('ok') || hit('start')) this.back(); return; } if (hit('up') || again && now.up) this.move(-1); else if (hit('down') || again && now.down) this.move(1); else if (hit('left') || again && now.left) this.side(-1); else if (hit('right') || again && now.right) this.side(1); else if (hit('ok')) { const a = document.activeElement; a?.nudge ? a.nudge(1) : a?.click?.(); } else if (hit('no') || hit('start')) this.back();
  }
}
