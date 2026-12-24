/** the places where the frame budget is checked: [x, z, yaw] or 'house:index' (inside its first room). Used by perf.mjs and perf-why.mjs */
export const PLACES = { square: [0, 50, Math.PI], street_low: [0, 62, 0], street_high: [2, 122, 0], forest: [-92, 38, -1.2], bamboo: [-70, 96, -1.1], garden: [84, 74, 1.1], house_a: 'machiya_a:0', house_b: 'machiya_b:1', house_minka: 'minka_a:0' };
