// What the dojo writes on the screen: the list of lessons and duels (washi), the line of the exercise with the real keys of the player, the touches of a duel. Keyboard, mouse and gamepad.
import './dojo.css';
import { key } from '../ui/keys.js';
const el = (tag, cls, html = '') => { const e = document.createElement(tag); e.className = cls; e.innerHTML = html; return e; };
const MOVES = { ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', Tab: 'down', Enter: 'ok', Space: 'ok', KeyE: 'ok', Escape: 'no', KeyP: 'no', Backspace: 'no' };

export class Sheet {
  constructor(G) {
    this.G = G; const r = this.root = el('div', 'dj'); (document.getElementById('ui') ?? document.body).append(r); this.list = el('div', 'dj-list'); this.line = el('div', 'dj-line'); this.score = el('div', 'dj-score', '<span class="me"></span><u style="text-decoration:none"></u><span class="him"></span>'); this.line.setAttribute('aria-live', 'polite'); r.append(this.list, this.line, this.score); this.open = false; this.sig = ''; this.pad = new Set(); this.escape = null;
    // before core/input.js: while the list is open its keys belong to it; during an exercise only Escape does
    addEventListener('keydown', e => { if (G.state !== 'play') return; const m = MOVES[e.code]; if (this.open) { if (m) { e.preventDefault(); e.stopImmediatePropagation(); if (!e.repeat || m === 'up' || m === 'down') this.act(m === 'down' && e.shiftKey ? 'up' : m); } } else if (e.code === 'Escape' && this.escape) { e.preventDefault(); e.stopImmediatePropagation(); this.escape(); } }, true);
  }
  sound(name) { this.G.events.emit('ui', { name }); }

  // ------------------------------------------------------------------ the list
  /** rows: [{ id, name, note, done, shut, rule }] ; pick(row), leave() */
  show(title, rows, pick, leave, at = 0) {
    this.rows = rows; this.pick = pick; this.leave = leave; this.at = Math.max(0, at); this.list.innerHTML = `<h2>${title}</h2>`; this.buttons = rows.map((r, i) => { if (r.rule) this.list.append(document.createElement('hr')); const b = el('button', (r.done ? 'done ' : '') + (r.shut ? 'shut' : ''), `<span>${r.name}</span><i${r.done ? ' role="img" aria-label="acquis"' : ''}></i>`); b.type = 'button'; b.tabIndex = -1; b.onmousemove = () => { if (this.at !== i) { this.at = i; this.mark(); } }; b.onclick = () => { this.at = i; this.act('ok'); }; this.list.append(b); return b; }); this.note = el('p', ''); this.list.append(this.note);
    this.mark(true); this.list.classList.add('on'); this.root.parentNode.classList.add('dj-open'); this.open = true; this.pads(true); this.sound('open');
  }
  mark(quiet) { this.buttons.forEach((b, i) => b.classList.toggle('at', i === this.at)); this.note.textContent = this.rows[this.at].note ?? ''; if (!quiet) this.sound('move'); }
  hide() { if (!this.open) return; this.open = false; this.list.classList.remove('on'); this.root.parentNode.classList.remove('dj-open'); }
  act(m) {
    if (!this.open) return; const n = this.rows.length; if (m === 'up' || m === 'down') { this.at = (this.at + (m === 'up' ? n - 1 : 1)) % n; return this.mark(); } if (m === 'no') { this.sound('back'); this.hide(); return this.leave(); } const r = this.rows[this.at]; if (r.shut) return this.sound('back'); this.sound('select'); this.hide(); this.pick(r);
  }
  /** gamepad: cross or left stick, A, B */
  pads(first) {
    const g = navigator.getGamepads?.().find(p => p?.connected); if (!g) return; const b = i => g.buttons[i]?.pressed, y = g.axes[1] ?? 0, now = new Set(); if (b(12) || y < -.55) now.add('up'); if (b(13) || y > .55) now.add('down'); if (b(0)) now.add('ok'); if (b(1) || b(9)) now.add('no'); if (!first) for (const a of now) if (!this.pad.has(a)) this.act(a); this.pad = now;
  }

  // ------------------------------------------------------------------ the exercise
  /** keys: names of actions ; n of max strokes are filled */
  tell(keys, text, n = 0, max = 0, leave = false) {
    const pad = this.G.input.usingPad, sig = `${keys}|${text}|${pad}|${max}|${leave}`; if (sig !== this.sig) { this.sig = sig; this.line.innerHTML = `<span>${keys.map(k => key(k, pad)).join(' ')}</span><span></span><b>${max > 1 ? '<i></i>'.repeat(max) : ''}</b>${leave ? `<em>${key('pause', pad)} quitter</em>` : ''}`; this.line.children[1].textContent = text; this.count = -1; } this.line.classList.add('on'); if (n !== this.count) { this.count = n; [...this.line.children[2].children].forEach((e, i) => e.classList.toggle('in', i < n)); }
  }
  good(v) { this.line.classList.toggle('ok', v); }
  quiet() { this.line.classList.remove('on', 'ok'); this.sig = ''; }
  touches(name, me, him, max = 3) { const [a, c, b] = this.score.children, f = n => Array.from({ length: max }, (_, i) => `<i class="${i < n ? 'in' : ''}"></i>`).join(''); a.innerHTML = f(me); b.innerHTML = f(him); c.textContent = name; this.score.classList.add('on'); }
  /** under a menu or the map nothing of this shows */
  veil(v) { this.root.classList.toggle('veil', v); }
  noScore() { this.score.classList.remove('on'); }
}
