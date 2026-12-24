// Names of the keys as they are printed on this keyboard (AZERTY, QWERTY ...), and their gamepad twins.
const GUESS = /^fr\b(?!-CA)/i.test(navigator.language) ? { KeyW: 'Z', KeyA: 'Q', KeyQ: 'A' } : {}, map = {};
export const layoutReady = (async () => { try { const m = await navigator.keyboard.getLayoutMap(); for (const c of ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyE', 'KeyR', 'KeyF', 'KeyC', 'KeyH', 'KeyP', 'KeyN', 'KeyT', 'KeyX', 'KeyQ', 'KeyG']) if (m.get(c)) map[c] = m.get(c).toUpperCase(); } catch { /* not available: guess from the language */ } })();
const FIXED = { Space: 'Espace', ShiftLeft: 'Maj', Tab: 'Tab', Escape: 'Échap', Enter: 'Entrée' };
export const label = code => map[code] ?? GUESS[code] ?? FIXED[code] ?? code.replace('Key', '');
const svg = d => `<svg viewBox="0 0 16 16" aria-hidden="true">${d}</svg>`;
const MOUSE = b => svg(`<rect x="3" y="1" width="10" height="14" rx="5"/><path d="M3 6.5h10M8 1v5.5"/>${b === 1 ? '<rect x="7" y="2.6" width="2" height="3.2" rx="1" fill="currentColor" stroke="none"/>' : `<path d="${b ? 'M8 1.4h1a3.8 3.8 0 0 1 3.8 3.8v1.1H8z' : 'M8 1.4H7a3.8 3.8 0 0 0-3.8 3.8v1.1H8z'}" fill="currentColor" stroke="none"/>`}`), DPAD = a => svg(`<path d="M6 2h4v4h4v4h-4v4H6v-4H2V6h4z"/><path transform="rotate(${a} 8 8)" d="M6.6 2.6h2.8v3.6H6.6z" fill="currentColor" stroke="none"/>`);
const cap = (s, name, pad) => `<kbd class="k${pad ? ' pad' : ''}"${name ? ` aria-label="${name}"` : ''}>${s}</kbd>`;
/** action -> [keyboard html, gamepad html] */
const T = {
  move: () => [['KeyW', 'KeyA', 'KeyS', 'KeyD'].map(c => cap(label(c))).join(''), cap('Stick G', 'stick gauche', 1)], look: () => [cap(MOUSE(1), 'souris'), cap('Stick D', 'stick droit', 1)],
  sprint: () => [cap(label('ShiftLeft')), cap('RB', '', 1)], jump: () => [cap(label('Space')), cap('A', '', 1)], dodge: () => [cap(label('KeyC')), cap('B', '', 1)], interact: () => [cap(label('KeyE')), cap(DPAD(0), 'croix haut', 1)],
  draw: () => [cap(label('KeyR')), cap('LB', '', 1)], attack: () => [cap(MOUSE(0), 'clic gauche'), cap('X', '', 1)], heavy: () => [cap(label('KeyF')), cap('Y', '', 1)], block: () => [cap(MOUSE(2), 'clic droit'), cap('LT', '', 1)], lock: () => [cap(label('Tab')), cap('R3', '', 1)],
  stance: () => [cap(label('KeyX')), cap('L3', '', 1)], kick: () => [cap(label('KeyQ')), cap('LT', '', 1) + cap('Y', '', 1)], snow: () => [cap(label('KeyG')), cap('L3 tenu', '', 1)],
  hat: () => [cap(label('KeyH')), cap('Select', '', 1)], map: () => [cap('M'), cap(DPAD(180), 'croix bas', 1)], mini: () => [cap(label('KeyV')), cap(DPAD(90), 'croix droite', 1)], pause: () => [cap(label('Escape')), cap('Start', '', 1)], confirm: () => [cap(label('Enter')), cap('A', '', 1)],
};
export const key = (action, pad) => T[action]()[pad ? 1 : 0];
export const CONTROLS = [['move', 'Marcher, courir'], ['look', 'Regarder'], ['sprint', 'Sprinter'], ['jump', 'Sauter, grimper'], ['dodge', 'Rouler, lâcher prise'], ['interact', 'Interagir'], ['draw', 'Dégainer, rengainer'], ['attack', 'Frapper (tenir au fourreau\u00a0: iaï)'], ['heavy', 'Coup puissant (tenir\u00a0: charger)'], ['block', 'Parer, dévier au dernier moment'], ['kick', 'Coup de pied (ouvre une garde)'], ['stance', 'Changer de garde'], ['snow', 'Neige aux yeux'], ['lock', 'Fixer un adversaire'], ['hat', 'Mettre ou ôter le chapeau'], ['map', 'Carte'], ['mini', 'Déplier la mini-carte'], ['pause', 'Pause']];
