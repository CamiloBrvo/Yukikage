// Stand-ins built from the catalogue, so every system can be played before (or without) the Blender models.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const box = (w, h, d, x, y, z, rx = 0) => { const g = new THREE.BoxGeometry(w, h, d); g.rotateX(rx); g.translate(x, y, z); return g; };
const wrap = (g, name) => ({ geometry: g, material: { name, color: null, isStandIn: true } });
/** -> { lods: [[part]], col: [geometry], extras } */
export function standIn(name, { size: [w, h, d], col, house }) {
  const parts = [], doors = [], anchors = [];
  // new places of the big valley whose pivot is the deck, or that one walks through or up
  if (/^(bridge_(wood|log|plank)|rope_bridge|boardwalk|jetty)/.test(name)) parts.push(wrap(mergeGeometries([box(w, .3, d, 0, -.15, /jetty/.test(name) ? d / 2 : 0), ...(/wood|rope/.test(name) ? [box(.12, .9, d, -w / 2, .45, 0), box(.12, .9, d, w / 2, .45, 0)] : [])]), 'wood_light'));
  else if (/^(castle|checkpoint)_gate/.test(name)) parts.push(wrap(mergeGeometries([box(w / 2 - 2.1, h, d, -w / 4 - 1.05, h / 2, 0), box(w / 2 - 2.1, h, d, w / 4 + 1.05, h / 2, 0), box(4.2, h - 4, d, 0, 2 + h / 2, 0)]), 'wood_dark'));
  else if (name === 'castle_stair_a') { const g = []; for (let i = 0; i < 24; i++) g.push(box(w, .5 * (i + 1), d / 24, 0, .25 * (i + 1), d / 2 - (i + .5) * d / 24)); parts.push(wrap(mergeGeometries(g), 'stone_block')); }
  else if (/^onsen_pool/.test(name)) parts.push(wrap(box(w, .3, d, 0, -.25, 0), 'stone_block'));
  else if (house || /machiya|storehouse|hall|gate/.test(name)) {
    const wh = h * .6, t = .25, run = d / 2 + 1, a = Math.atan2(h - wh, run), L = Math.hypot(h - wh, run); let walls;
    if (house) { walls = [box(w, wh, t, 0, wh / 2, -d / 2), box(t, wh, d, -w / 2, wh / 2, 0), box(t, wh, d, w / 2, wh / 2, 0), box(w / 2 - .9, wh, t, -w / 4 - .45, wh / 2, d / 2), box(w / 2 - .9, wh, t, w / 4 + .45, wh / 2, d / 2), box(1.8, wh - 2.2, t, 0, 2.2 + (wh - 2.2) / 2, d / 2), box(w, .3, d, 0, 0, 0)];
      doors.push({ name: 'door_1', parts: [wrap(box(1.8, 2.2, .08, 0, 1.1, 0), 'shoji')], pos: [0, .15, d / 2 + .1], slide: -1.7 }); anchors.push(['anchor_lamp_1', [0, 2.2, 0]], ['anchor_room', [0, wh / 2, 0], [w / 2 - .2, wh / 2, d / 2 - .2]], ['anchor_sit', [1.5, .15, -1]], ['anchor_fire', [-1.5, .2, -1]]); }
    else walls = [box(w, wh, d, 0, wh / 2, 0)];
    parts.push(wrap(mergeGeometries(walls), 'plaster_white')); parts.push(wrap(mergeGeometries([box(w + 1.6, .25, L, 0, (h + wh) / 2 - .1, run / 2, a), box(w + 1.6, .25, L, 0, (h + wh) / 2 - .1, -run / 2, -a)]), 'tile_roof'));
  } else if (name === 'pagoda_a') { const g = []; for (let i = 0; i < 5; i++) { const s = 1 - i * .13; g.push(box(6.5 * s, 4.4, 6.5 * s, 0, 2.2 + i * 5, 0), box(10 * s, .4, 10 * s, 0, 4.6 + i * 5, 0)); } g.push(box(.3, 7, .3, 0, 28, 0)); parts.push(wrap(mergeGeometries(g), 'wood_dark')); }
  else if (/pavilion|shrine_well|belltower/.test(name)) { const g = [box(w, .8, d, 0, .4, 0), box(w, .4, d, 0, h * .6, 0), box(w * .5, h * .3, d * .5, 0, h * .8, 0)]; for (const x of [-1, 1]) for (const z of [-1, 1]) g.push(box(.35, h * .6, .35, x * w * .36, h * .3, z * d * .36)); parts.push(wrap(mergeGeometries(g), 'wood_red')); }
  else if (/torii/.test(name)) parts.push(wrap(mergeGeometries([box(.5, h, .5, -w * .33, h / 2, 0), box(.5, h, .5, w * .33, h / 2, 0), box(w, .5, .7, 0, h - .25, 0), box(w * .85, .35, .4, 0, h * .75, 0)]), 'wood_red'));
  else if (/bridge/.test(name)) parts.push(wrap(mergeGeometries([box(w, .3, d, 0, 1.05, 0), box(.12, .9, d, -w / 2, 1.6, 0), box(.12, .9, d, w / 2, 1.6, 0)]), 'wood_red'));
  else if (/pine|cedar|bare|maple|persimmon|plum|bamboo/.test(name)) { const t = new THREE.CylinderGeometry(.12, .3, h * .8, 7); t.translate(0, h * .4, 0); parts.push(wrap(t, 'bark_a')); const c = new THREE.ConeGeometry(w * .42, h * .75, 8); c.translate(0, h * .62, 0); parts.push(wrap(c, /maple/.test(name) ? 'fabric_red' : 'leaf_standin')); return { lods: [parts], col: [t], doors, anchors }; }
  else if (/steps/.test(name)) { const g = []; for (let i = 0; i < 5; i++) g.push(box(w, .2 * (i + 1), .48, 0, .1 * (i + 1), d / 2 - .24 - i * .48)); parts.push(wrap(mergeGeometries(g), 'stone_block')); }
  else if (/rock|cliff|pile|pebbles/.test(name)) { const g = new THREE.IcosahedronGeometry(.5, 2); g.scale(w, h * 1.3, d); g.translate(0, h * .35, 0); parts.push(wrap(g, /snow/.test(name) ? 'snow_cap' : 'rock_a')); }
  else parts.push(wrap(box(w, h, d, 0, h / 2, 0), /lantern/.test(name) ? 'glow_paper' : 'wood_light'));
  if (/lantern|campfire/.test(name)) anchors.push([/fire/.test(name) ? 'anchor_fire' : 'anchor_lamp_1', [0, h * .8, 0]]);
  return { lods: [parts], col: col === 'none' ? [] : parts.map(p => p.geometry), doors, anchors };
}
