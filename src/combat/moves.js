// The hero's book: moves, stances, chains and the three difficulty levels. Numbers only, no behaviour (hero.js plays them, combat.js applies them).
//
// move: clip + old (used while the clip is missing), dmg (a bandit has about 100), post (share of a normal posture bar), cost (stamina), reach (longest step towards a target)
//   heavy: strong blow, goes through light armour | strong: interrupts | opens: throws a raised guard aside | low: slips under a guard held high | through: runs past the target | speed, from (s), body: a kick, no blade
export const MOVES = {
  cut1: { clip: 'la1', old: 'attack1', dmg: 19, post: .08, cost: .085, reach: 1.7 }, cut2: { clip: 'la2', old: 'attack2', dmg: 19, post: .08, cost: .085, reach: 1.6 }, cut3: { clip: 'la3', old: 'attack3', dmg: 22, post: .10, cost: .095, reach: 1.7 },
  cut4: { clip: 'la4', old: 'attack2', dmg: 25, post: .14, cost: .105, reach: 2, strong: true }, cut5: { clip: 'la5', old: 'attack3', dmg: 26, post: .18, cost: .13, reach: 2.4, strong: true, twice: .55 },
  rise: { clip: 'hv_rise', old: 'heavy', dmg: 30, post: .55, cost: .16, reach: 1.7, strong: true, opens: true }, thrust: { clip: 'la4', old: 'attack3', dmg: 38, post: .26, cost: .13, reach: 3, strong: true, pierce: true, speed: .96 },
  heavy0: { clip: 'hv_release', old: 'heavy', dmg: 36, post: .34, cost: .16, reach: 2, heavy: true }, heavy1: { clip: 'hv_release', old: 'heavy', dmg: 52, post: .52, cost: .20, reach: 2.4, heavy: true }, heavy2: { clip: 'hv_release', old: 'heavy', dmg: 80, post: .95, cost: .26, reach: 2.8, heavy: true, opens: true },
  run: { clip: 'run_cut', old: 'attack2', dmg: 30, post: .24, cost: .11, reach: 4, strong: true, through: true }, leap: { clip: 'jump_cut', old: 'heavy', dmg: 50, post: .5, cost: .2, reach: 3.2, heavy: true },   // from the ground, at a run
  air: { clip: 'jump_cut', old: 'heavy', dmg: 34, post: .34, cost: .2, reach: 1.8, heavy: true },                                                                                         // out of a jump: steered by hero.js fly()
  low: { clip: 'low_cut', old: 'attack1', dmg: 14, post: .15, cost: .05, reach: 1.7, low: true }, counter: { clip: 'dodge_counter', old: 'attack2', dmg: 42, post: .36, cost: .05, reach: 2.4, strong: true, fast: true }, riposte: { clip: 'riposte', old: 'attack3', dmg: 44, post: .16, cost: .04, reach: 2.2, strong: true, pierce: true, fast: true },
  iai: { clip: 'iai_cut', old: 'attack2', dmg: 34, post: .3, cost: .08, reach: 2.6, strong: true, draws: true }, iaiFull: { clip: 'iai_cut', old: 'attack2', dmg: 92, post: .8, cost: .16, reach: 3.6, heavy: true, draws: true, pierce: true },
  kick: { clip: 'kick', old: 'interact', dmg: 5, post: .24, cost: .12, reach: .9, body: true, opens: true }, snow: { clip: 'low_cut', old: 'attack1', dmg: 0, post: 0, cost: .06, reach: .3, snow: true },
};

/** speed, dmg, post, cost: factors ; parry: seconds in which a guard just raised turns a blow aside ; charge: how fast a heavy cut ripens ; walk: clips of the pose ; soft: enemy styles this stance is good against */
export const STANCES = {
  mid: { name: 'Garde moyenne', set: null, chain: ['cut1', 'cut2', 'cut3', 'cut4', 'cut5'], speed: 1, dmg: 1, post: 1, cost: 1, parry: .18, charge: 1, move: 1 },
  high: { name: 'Garde haute', set: 'jodan', chain: ['cut1', 'cut3', 'rise', 'heavy0'], speed: .9, dmg: 1.38, post: 1.6, cost: 1.3, parry: .13, charge: 1.4, move: .94 },
  low: { name: 'Garde basse', set: 'gedan', chain: ['low', 'cut2', 'cut3', 'low', 'cut4', 'cut5'], speed: 1.17, dmg: .76, post: .8, cost: .72, parry: .25, charge: .85, move: 1.06 },
};
export const ORDER = ['mid', 'high', 'low'];
/** the clips of the walking guard, renamed per stance: c_idle <- jodan_idle ... */
export const POSES = ['idle', 'walk', 'back', 'left', 'right'];

/** hurt: damage taken ; window: parry ; gap: pause between enemy attacks ; tokens: how many may attack in turn, crowd: the same when four or more stand around ; feint, late: chance of tricks ; health: of the enemies
 *  wits: chance to break out of a chain, after `row` cuts in a row ; guard: factor on the use of the guard ; more: chance of one more blow in a row ; learn: blows stopped by a held guard before he looks for a way around it
 *  against several: pack: factor on wits and more (they get in each other's way), mass: factor on the wounds they take ; both grow with their number (C.press) */
export const LEVELS = {
  calme: { name: 'Paisible', hurt: .55, window: 1.45, gap: 1.5, tokens: 1, crowd: 1, feint: 0, late: .06, health: .85, aim: .75, wits: .5, row: 3, guard: .7, more: 0, learn: 4, pack: .3, mass: 1.4 },
  normal: { name: 'Juste', hurt: 1, window: 1, gap: 1, tokens: 2, crowd: 2, feint: .13, late: .18, health: 1, aim: 1, wits: .9, row: 2, guard: 1, more: .1, learn: 3, pack: .35, mass: 1.4 },
  rude: { name: 'Impitoyable', hurt: 1.4, window: .78, gap: .74, tokens: 2, crowd: 3, feint: .24, late: .3, health: 1.12, aim: 1.15, wits: 1, row: 1, guard: 1.35, more: .45, learn: 2, pack: .5, mass: 1.2 },
};
export const levelOf = S => LEVELS[S?.difficulty] ?? LEVELS.normal;
