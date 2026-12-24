// The bandits' book: bodies (KINDS, one model each), roles (weapon and way of fighting) and their blows (BLOWS). Behaviour lives in brain.js, the body in enemy.js.

/** guard: chance to block, slip: chance to jump back, gap: seconds between two attacks, ring: distance kept while circling, tough: resistance of the posture, tempo: speed of the attack clips */
export const KINDS = {
  bandit_a: { name: 'Bandit', health: 110, dmg: [18, 26], run: 3.7, walk: 1.25, guard: .58, slip: .12, gap: [1.2, 2.5], ring: 3.1, tough: 1, tempo: .92, tint: 0x5a3b2c, role: 'sword' },
  bandit_b: { name: 'Éclaireur', health: 88, dmg: [14, 20], run: 4.7, walk: 1.4, guard: .18, slip: .42, gap: [.9, 2], ring: 3.5, tough: .8, tempo: 1.1, tint: 0x3c4a5c, role: 'knife' },
  bandit_chief: { name: 'Chef des bandits', health: 320, dmg: [22, 36], run: 3.5, walk: 1.15, guard: .5, slip: .08, gap: [1.4, 2.6], ring: 3.0, tough: 2.3, tempo: .95, tint: 0x7a1f1a, role: 'chief' },
};

/**
 * clip: first one that exists ; go: distance at which it starts ; near: distance at the moment of the blow ; max: longest step ; k: damage factor (heavy blows use the second number of dmg) ; tempo: extra speed factor
 * heavy: costs the guard more ; red: cannot be blocked nor parried, announced by a red glint, step out of the way ; body: 'kick' | 'grab' (no blade) ; low: at the legs ; slam: shakes the ground
 */
export const BLOWS = {
  cut: { clip: ['e_attack1'], go: 2.15, near: 1.2, max: 1.35 }, over: { clip: ['e_attack2'], go: 2.3, near: 1.2, max: 1.35, heavy: true }, back: { clip: ['la2', 'e_attack1'], go: 2.6, near: 1.15, max: 1.3, tempo: .74, k: .85 }, flat: { clip: ['la3', 'e_attack2'], go: 2.6, near: 1.15, max: 1.4, tempo: .72, k: .9 },
  point: { clip: ['la4', 'e_attack1'], go: 2.8, near: 1.3, max: 1.8, tempo: .66 }, red: { clip: ['heavy'], go: 2.75, near: 1.2, max: 1.9, tempo: .86, heavy: true, red: true }, leap: { clip: ['jump_cut', 'heavy'], go: 4.4, near: 1.2, max: 3.3, tempo: .82, heavy: true, red: true },
  stab: { clip: ['la1', 'e_attack1'], go: 1.8, near: .82, max: 1.3, tempo: .62, k: .8 }, stab2: { clip: ['la2', 'e_attack1'], go: 2.2, near: .8, max: 1.3, tempo: .8, k: .7 }, stab3: { clip: ['la3', 'e_attack2'], go: 2.2, near: .8, max: 1.4, tempo: .78, k: .9 }, low: { clip: ['low_cut', 'e_attack1'], go: 2.1, near: .95, max: 1.4, tempo: .72, low: true },
  thrust: { clip: ['sp_thrust', 'e_attack1'], go: 3.35, near: 2.0, max: 1.5 }, sweep: { clip: ['sp_sweep', 'e_attack2'], go: 2.5, near: 1.7, max: .9, heavy: true }, smash: { clip: ['club_smash', 'heavy'], go: 2.45, near: 1.4, max: 1.5, heavy: true, red: true, slam: true },
  shove: { clip: ['kick', 'e_attack1'], go: 1.75, near: 1.0, max: .8, tempo: .7, k: .35, body: 'kick' }, grab: { clip: ['grab', 'e_attack1'], go: 2.0, near: .84, max: 1.4, tempo: .72, k: .6, body: 'grab', red: true },
};

/**
 * weapon: mesh of weapons.glb (null: his own katana), from: where its cutting part starts, idle: pose with it ; plans: [[blows in a row], weight] ; phase2: the same once he is angry
 * breaker: plans against somebody who hides behind his guard ; more: the blow added to a row on the hardest level
 * weak: the hero's stance that troubles this one (posture and damage x 1.35) ; open: how badly a heavy or low blow surprises his guard
 */
export const ROLES = {
  sword: { weak: 'mid', health: 1.6, more: 'back', breaker: [[['shove', 'cut'], 2], [['red'], 1.5], [['low', 'over'], 1]], plans: [[['cut'], 3], [['over'], 1.4], [['cut', 'back'], 2], [['cut', 'back', 'flat'], .9], [['point'], .9], [['shove', 'cut'], .5], [['red'], .45]] },
  spear: { title: 'Lancier', weapon: 'spear', from: .85, idle: 'sp_idle', weak: 'low', health: 1.4, more: 'thrust', breaker: [[['shove', 'thrust'], 2], [['sweep', 'thrust'], 1.4]], guard: .12, slip: .3, ring: 4.1, gap: [1.3, 2.6], run: 3.4, tempo: .95, plans: [[['thrust'], 3], [['thrust', 'thrust'], 1.4], [['sweep'], 1]], close: [[['sweep'], 2], [['shove'], 2]] },
  club: { title: 'Brute à la massue', weapon: 'club', from: .3, pad: .1, idle: 'club_idle', weak: 'high', health: 1.75, guard: 0, slip: 0, ring: 2.8, gap: [1.7, 3], run: 2.7, walk: 1, tough: 1.8, tempo: .94, dmg: [20, 34], armor: true, plans: [[['smash'], 3], [['shove', 'smash'], 1.2], [['grab'], .5]] },
  bow: { title: 'Archer', weapon: 'bow', idle: 'bow_idle', weak: 'mid', health: .85, guard: 0, slip: .55, ring: 12, gap: [1.7, 3.2], run: 4, tough: .7, dmg: [15, 22], plans: [[['shove'], 1]] },
  knife: { title: 'Lame vive', weapon: 'knife', from: .05, pair: true, weak: 'mid', health: 1.55, more: 'stab3', breaker: [[['shove', 'stab'], 2], [['low', 'stab2', 'stab3'], 1.4]], guard: .14, slip: .56, ring: 3.3, gap: [.9, 2], tempo: 1, plans: [[['stab', 'stab2'], 2.4], [['stab', 'stab2', 'stab3'], 1.6], [['low'], 1], [['low', 'stab2'], .8], [['shove', 'stab'], .5]] },
  chief: { weak: 'high', more: 'back', breaker: [[['red'], 1.5], [['grab'], 1], [['shove', 'over'], 1]], plans: [[['cut', 'back'], 2], [['over'], 1.6], [['cut', 'back', 'flat'], 1.1], [['red'], 1], [['grab'], .7], [['point'], .7]], phase2: [[['cut', 'back', 'red'], 1.6], [['flat', 'back', 'point'], 1.6], [['leap'], 1.4], [['red'], 1], [['shove', 'over'], 1], [['grab'], .6]] },
};

/** weapons handed out in the camps of public/layout.json, in the order of each group ; an entry of the level may say it itself: { role: 'spear' } */
const GROUPS = { camp_est: ['sword', 'knife', 'spear'], camp_ouest: ['chief', 'bow', 'club'], sentier: ['sword'], guetteur: ['bow'], nord: ['knife'], tour_haut: ['chief', 'bow', 'spear'], tour_porte: ['club', 'knife'], pont: ['spear'], bois_noir: ['sword', 'club'], route_sud: ['sword', 'bow', 'spear'] };
/** specs -> the same with a role each */
export function cast(specs) { const n = {}; return specs.map(s => { const g = s.group ?? '', i = n[g] = (n[g] ?? -1) + 1; return { ...s, role: s.role ?? GROUPS[g]?.[i] ?? (s.kind === 'bandit_a' && i % 4 === 2 ? 'spear' : KINDS[s.kind]?.role ?? 'sword') }; }); }
/** body and role merged into one sheet */
export function sheet(kind, role) { const k = KINDS[kind] ?? KINDS.bandit_a, r = ROLES[role] ?? ROLES[k.role]; return { ...k, ...r, role: ROLES[role] ? role : k.role, health: Math.round(k.health * (r.health ?? 1)), name: role === k.role ? k.name : r.title ?? k.name }; }
