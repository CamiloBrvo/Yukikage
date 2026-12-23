// Every placeable asset: file, footprint in metres [width x, height y, depth z] (front = +Z), LOD ranges, collision mode.
// col: 'node' = the asset ships a <name>_col mesh, 'mesh' = collide with the last LOD, 'none' = walk through.
const A = (file, size, lod, col = 'node', extra = {}) => ({ file, size, lod, col, ...extra });
export const CATALOG = {
  // houses.glb
  machiya_a: A('houses', [7, 7.6, 9], [45, 1e9], 'node', { house: true }), machiya_b: A('houses', [9, 8, 8], [45, 1e9], 'node', { house: true }), machiya_c: A('houses', [5.5, 7, 9], [45, 1e9]),
  minka_a: A('houses', [11, 8.5, 8], [45, 1e9], 'node', { house: true }), teahouse_a: A('houses', [9, 5.6, 8], [45, 1e9], 'node', { house: true }), storehouse_a: A('houses', [5, 6.5, 6.5], [45, 1e9]),
  // landmarks.glb
  pagoda_a: A('landmarks', [10, 33, 10], [90, 1e9]), pavilion_lake: A('landmarks', [15, 11, 15], [80, 1e9]), hall_a: A('landmarks', [15, 11, 11], [70, 1e9]), gate_a: A('landmarks', [11, 10.5, 6], [60, 1e9]),
  torii_a: A('landmarks', [8, 7, 1.2], [50, 1e9]), torii_small: A('landmarks', [3.6, 3.6, .7], [35, 1e9]), shrine_well: A('landmarks', [5, 5.2, 5], [45, 1e9]), belltower_a: A('landmarks', [5, 6.5, 5], [45, 1e9]),
  bridge_section: A('landmarks', [3.4, 2.2, 6], [45, 1e9]), bridge_koi: A('landmarks', [2.8, 2.6, 9], [45, 1e9]),
  // props.glb
  lantern_stone_a: A('props', [.9, 2.1, .9], [22, 1e9]), lantern_post_a: A('props', [1.1, 2.6, 1.1], [25, 1e9]), lantern_red: A('props', [.5, .9, .5], [18, 1e9], 'none'), lantern_white: A('props', [.5, .8, .5], [18, 1e9], 'none'),
  wall_a: A('props', [4, 2.4, .8], [35, 1e9]), wall_corner: A('props', [.9, 2.5, .9], [35, 1e9]), wall_gate: A('props', [4, 3.6, 2], [40, 1e9]), fence_a: A('props', [3, 1.2, .2], [25, 160]),
  steps_a: A('props', [3.4, 1, 2.4], [35, 1e9]), stepstone_a: A('props', [.9, .2, .8], [20, 90]), crate_a: A('props', [.9, .8, .9], [18, 120]), barrel_a: A('props', [.8, .9, .8], [18, 120]), sacks_a: A('props', [1.2, .8, .9], [18, 90]),
  cart_a: A('props', [1.6, 1.4, 3], [22, 160]), well_a: A('props', [2, 2.8, 2], [25, 1e9]), stall_a: A('props', [3.2, 2.9, 2.2], [28, 1e9]), signpost_a: A('props', [.9, 2.2, .3], [20, 140]), nobori_a: A('props', [.9, 4.4, .3], [25, 200]),
  haypile_a: A('props', [2.6, 1.6, 2.6], [22, 160]), snowpile_a: A('props', [3, 1, 2.4], [22, 160]), dummy_a: A('props', [.8, 1.9, .6], [22, 120]), firewood_a: A('props', [2.4, 1.3, .7], [20, 110]), boat_a: A('props', [1.5, .9, 5], [25, 200]),
  campfire_a: A('props', [1.2, .6, 1.2], [20, 120]), tent_a: A('props', [3.6, 2.4, 3.6], [28, 1e9]), jizo_a: A('props', [.5, 1, .5], [16, 90]), offering_a: A('props', [1.4, 1, .8], [20, 120]), bench_a: A('props', [1.8, .5, .6], [18, 100]),
  // trees.glb
  pine_a: A('trees', [8, 11, 8], [26, 75, 1e9], 'node'), pine_b: A('trees', [6, 8, 6], [24, 70, 1e9], 'node'), pine_c: A('trees', [9, 6, 7], [24, 70, 1e9], 'node'), cedar_a: A('trees', [6, 21, 6], [28, 80, 1e9], 'node'), cedar_b: A('trees', [5, 16, 5], [26, 75, 1e9], 'node'),
  bare_a: A('trees', [8, 9, 8], [24, 70, 1e9], 'node'), bare_b: A('trees', [6, 7, 6], [22, 65, 1e9], 'node'), maple_a: A('trees', [7, 7, 7], [24, 70, 1e9], 'node'), persimmon_a: A('trees', [6, 6.5, 6], [22, 65, 1e9], 'node'), plum_a: A('trees', [5, 5, 5], [22, 65, 1e9], 'node'),
  bamboo_a: A('trees', [3, 10, 3], [22, 60, 1e9], 'node'), bamboo_b: A('trees', [2.4, 8, 2.4], [20, 55, 1e9], 'node'),
  // plants.glb
  bush_round_a: A('plants', [1.8, 1.3, 1.8], [14, 40, 170], 'none'), bush_round_b: A('plants', [2.6, 1.6, 2.4], [14, 40, 170], 'none'), shrub_bare_a: A('plants', [1.8, 1.7, 1.8], [12, 34, 120], 'none'), berries_a: A('plants', [1.5, 1.4, 1.5], [12, 34, 120], 'none'),
  grass_a: A('plants', [.9, .6, .9], [8, 24, 60], 'none'), grass_b: A('plants', [1.2, 1, 1.2], [8, 24, 70], 'none'), reeds_a: A('plants', [1.6, 1.9, 1.6], [12, 34, 120], 'none'), flower_violet_a: A('plants', [.9, .7, .9], [8, 24, 70], 'none'), flower_red_a: A('plants', [.8, .8, .8], [8, 24, 70], 'none'), fern_a: A('plants', [1.2, .6, 1.2], [8, 24, 60], 'none'),
  // rocks.glb
  rock_a: A('rocks', [3.4, 2.4, 3], [22, 70, 1e9], 'node'), rock_b: A('rocks', [4.6, 3.2, 3.6], [22, 70, 1e9], 'node'), rock_c: A('rocks', [2, 1.2, 1.7], [18, 60, 1e9], 'node'), rock_d: A('rocks', [6, 6.5, 5], [28, 80, 1e9], 'node'),
  pebbles_a: A('rocks', [1.6, .25, 1.6], [12, 60], 'none'), cliff_a: A('rocks', [16, 12, 8], [50, 1e9], 'node'), cliff_b: A('rocks', [12, 17, 8], [50, 1e9], 'node'),
};
