// Everything the hero can find out about the shapes around him: walls, ledges, overhanging eaves, vaults, landing spots. Pure queries, nothing moves here.
import * as THREE from 'three';
import { CATALOG } from '../core/catalog.js';

export const BODY_R = .3, BODY_H = 1.75, WALL = .42, HANG = 1.95, WALKABLE = .616;   // cos 52 deg
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), DOWN = V(0, -1, 0);
const t1 = V(), t2 = V(), t3 = V(), probe = V();
export const flat = v => { const l = Math.hypot(v.x, v.z); return l < 1e-5 ? V(0, 0, 0) : V(v.x / l, 0, v.z / l); };
/** right hand side of a horizontal direction */ export const rightOf = f => V(-f.z, 0, f.x);
export const turn = (v, a) => { const c = Math.cos(a), s = Math.sin(a); return V(v.x * c + v.z * s, 0, -v.x * s + v.z * c); };
export const yawOf = v => Math.atan2(v.x, v.z);

const isFoliage = kind => /^(trees|plants)$/.test(CATALOG[kind]?.file ?? '');
/** may the hero hold on to this collider? */
export const climbable = it => (it.climb !== false || (it.kind === 'door' && it.ref?.open < .02)) && !isFoliage(it.kind);   // closed doors are part of the wall
const HOLD = { terrain: false, filter: climbable }, SOLID = { terrain: true };

export class Parkour {
  constructor(G) { this.G = G; this.col = G.world.col; this.H = G.world.height; }
  ray(o, d, far, opts) { return this.col.raycast(o, d, far, opts); }
  /** can the body stand (or hang) with its feet at p? The lowest 25 cm are ignored so that slopes and small steps do not count */
  free(p, r = .25, h = BODY_H, lift = .28, tol = .05) { probe.set(p.x, p.y + lift, p.z); this.col.capsule(probe, r, h - lift); return Math.hypot(probe.x - p.x, probe.y - p.y - lift, probe.z - p.z) < tol && p.y + .2 > this.H(p.x, p.z); }

  /** nearest wall ahead at several heights: { d, n (horizontal, towards the hero), item, point, low, high } or null */
  wall(pos, dir, far, heights = [.35, .9, 1.4], minHits = 1, opts = HOLD) {
    let best = null, hits = 0, high = false; const n = V();
    for (const h of heights) { const r = this.ray(t1.set(pos.x, pos.y + h, pos.z), dir, far, opts); if (!r || Math.abs(r.normal.y) > .8 || r.normal.dot(dir) > -.2) continue; hits++; high = h; const f = flat(r.normal); n.addScaledVector(f, 1 / (.15 + r.distance)); if (!best || r.distance < best.d) best = { d: r.distance, item: r.item, point: r.point, ny: r.normal.y }; }
    if (!best || hits < minHits) return null; best.n = flat(n); if (best.n.lengthSq() < .5) return null; best.hits = hits; best.high = high; return best;
  }

  /**
   * A top edge in front of the body, between minH and maxH above the feet. dir: horizontal, towards the wall.
   * -> { top, edge (point on the rim), n (horizontal, out of the wall), stand (Vector3 or null), item, hang (feet position when hanging) } or null
   */
  ledge(pos, dir, minH, maxH, { depths = [.46, .53, .68, .88, 1.1], needStand = false } = {}) {
    const roof = this.ray(t1.set(pos.x, pos.y + 1, pos.z), UP, maxH - .55, { terrain: false }), sy = Math.min(pos.y + maxH + .35, roof ? roof.point.y - .06 : Infinity);
    for (const d of depths) {
      const x = pos.x + dir.x * d, z = pos.z + dir.z * d, g = this.ray(t1.set(x, sy, z), DOWN, sy - pos.y - minH, SOLID); if (!g || g.distance < .02 || g.point.y > pos.y + maxH) continue;
      if (g.item && !climbable(g.item)) continue; const top = g.point.y; if (!g.item && top < pos.y + .3) continue;
      const ay = Math.min(top + .3, sy); if (this.ray(t1.set(pos.x, ay, pos.z), dir, d - .02, { terrain: false })) continue;   // something else is in between
      let face = null; for (const dy of [.07, .16, .3, .03]) { const f = this.ray(t1.set(pos.x, top - dy, pos.z), dir, d + .35, SOLID); if (f && Math.abs(f.normal.y) < .85 && f.normal.dot(dir) < -.15) { face = f; break; } }
      const n = face ? flat(face.normal) : dir.clone().negate(), edge = face ? face.point.clone() : V(x - dir.x * .1, top, z - dir.z * .1); edge.y = top;
      const gap = this.ray(t1.set(edge.x - n.x * .16, top + .3, edge.z - n.z * .16), UP, 1.05, { terrain: false }), stand = gap ? null : this.standAt(edge, n, top), L = { top, edge, n, stand, item: g.item, normal: g.normal, hang: V(edge.x + n.x * WALL, top - HANG, edge.z + n.z * WALL) };
      if (needStand && !stand) continue; return L;
    }
    return null;
  }
  /** is the place behind the rim a crawl space under a roof? Then the roof itself is the better goal */
  cramped(L) { const u = L.stand && this.ray(t1.set(L.stand.x, L.stand.y + 1, L.stand.z), UP, 1.7, { terrain: false }); return !!u; }
  /** a place to stand behind a rim, also just behind a railing or beside a post */
  standAt(edge, n, top) {
    const rail = this.ray(t2.set(edge.x + n.x * .1, top + .6, edge.z + n.z * .1), t3.set(-n.x, 0, -n.z), 1.4, { terrain: false }), room = rail ? rail.distance - .1 : 9;
    for (const s of [0, .32, -.32, .62, -.62]) for (const d of s ? [.36, .6] : [.36, .52, .72, .95, 1.2]) { if (!s && d > .4 && d > room) break; const x = edge.x - n.x * d - n.z * s, z = edge.z - n.z * d + n.x * s, g = this.ray(t1.set(x, top + .55 + d * .5, z), DOWN, 2 + d * .5, SOLID); if (!g || g.normal.y < WALKABLE || g.distance < .02 || g.item?.kind === 'door') continue;
      const p = g.point; if (p.y < top - (s ? .3 : 1.25)) continue; if (s && this.ray(t2.set(edge.x + n.x * .15, top + .6, edge.z + n.z * .15), t3.set(p.x - edge.x - n.x * .15, 0, p.z - edge.z - n.z * .15).normalize(), Math.hypot(d + .15, s), { terrain: false })) continue; if (this.free(p)) return p; }
    return null;
  }

  /** the way around an eave or a floor slab above the head: walks outwards under it until it ends. -> a ledge to hang from, with .out = distance, or null */
  overhang(pos, n, reach = 3.2, prefer = null) { return this.way(pos, n, reach, prefer, .75) ?? this.way(pos, n, reach, prefer, 1.2); }   // the second try passes over a railing
  way(pos, n, reach, prefer, chest) {
    const dirs = [0, .5, -.5, 1, -1, 1.57, -1.57, 2.4, -2.4].map(a => turn(n, a)); if (prefer) dirs.sort((a, b) => b.dot(prefer) - a.dot(prefer)); const base = pos.y + chest; let best = null;
    for (const D of dirs) {
      const block = this.ray(t1.set(pos.x, base, pos.z), D, 3.6, { terrain: false }), maxD = Math.min(3.1, block ? block.distance - .45 : 9); let yU = null, yLow = null, edge = 0;
      for (let d = 0; d <= maxD; d += .14) { const u = this.ray(t1.set(pos.x + D.x * d, base, pos.z + D.z * d), UP, reach + .2, { terrain: false }), y = u ? u.point.y : 99; if (yU === null) { if (y > pos.y + reach) { if (d > .5) break; continue; } yU = y; yLow = y; continue; } if (y > yU + .7) { edge = d; break; } yU = y; yLow = Math.min(yLow, y); }
      if (!edge || yU === null) continue; if (best && best.out <= edge) continue;
      const ox = pos.x + D.x * (edge + .45), oz = pos.z + D.z * (edge + .45); let f = null; for (const dy of [.05, .12, .22, .36]) { f = this.ray(t1.set(ox, yU + dy, oz), t2.copy(D).negate(), 1.1, { terrain: false }); if (f) break; } if (!f) continue;
      const fn = flat(f.normal), nn = fn.dot(D) > .3 ? fn : D.clone(), from = V(f.point.x + nn.x * WALL, yU - HANG + .25, f.point.z + nn.z * WALL), L = this.ledge(from, nn.clone().negate(), HANG - .55, HANG + .85); if (!L) continue;
      if (!this.free(L.hang, .2, 1.7, .1, .12) || !L.stand) continue; L.out = edge; L.dir = D; L.low = yLow; L.over = chest > 1; best = L; if (D === dirs[0]) break;
    }
    return best;
  }

  /** a low obstacle that can be crossed in one move: { top, land (Vector3), n, dist, edge } or null */
  vault(pos, dir, speed) {
    const reach = .5 + speed * .13; let hit = null; for (const h of [.42, .75, 1.05]) { const r = this.ray(t1.set(pos.x, pos.y + h, pos.z), dir, reach, { terrain: false }); if (r && (!hit || r.distance < hit.distance)) hit = r; } if (!hit || Math.abs(hit.normal.y) > .45 || hit.normal.dot(dir) > -.72 || hit.item.kind === 'door' || isFoliage(hit.item.kind)) return null;
    const bx = hit.point.x - dir.x * .12, bz = hit.point.z - dir.z * .12, base = this.col.ground(bx, pos.y, bz, .45, 1)?.point.y ?? pos.y, tx = hit.point.x + dir.x * .06, tz = hit.point.z + dir.z * .06;
    const tp = this.ray(t1.set(tx, base + 1.75, tz), DOWN, 1.4, { terrain: false }); if (!tp || tp.distance < .02) return null; const top = tp.point.y, h = top - base; if (h < .46 || h > 1.36) return null;
    let ridge = top; for (let d = .15; d < 2.1; d += .15) { const g = this.col.ground(tx + dir.x * d, base, tz + dir.z * d, 1.7, 4.5); if (!g) return null; if (g.point.y > top + .25) return null; ridge = Math.max(ridge, g.point.y);
      if (g.point.y < top - .4 && g.normal.y > WALKABLE) { const land = V(tx + dir.x * (d + .38), 0, tz + dir.z * (d + .38)), l = this.col.ground(land.x, base, land.z, 1, 3); if (!l || l.normal.y < WALKABLE || l.point.y > base + .5 || l.point.y < base - 1.9 || l.point.y < this.G.world.water - .9) return null; land.y = l.point.y;
        if (!this.free(land) || this.ray(t1.set(pos.x, ridge + .62, pos.z), dir, hit.distance + d + .5, { terrain: false })) return null; return { top: ridge, land, n: flat(hit.normal), dist: hit.distance + d + .38, edge: hit.point, item: hit.item, h }; } }
    return null;
  }

  /** the rim of what the hero stands on, seen from above. -> a ledge or null (when the drop is too small) */
  brink(pos, dir, minDrop = 2.1) {
    for (let d = .2; d < 1.5; d += .15) { const x = pos.x + dir.x * d, z = pos.z + dir.z * d, g = this.col.ground(x, pos.y, z, .5, minDrop); if (g && g.point.y > pos.y - (minDrop - .1)) { if (g.point.y > pos.y + .6) return null; continue; }
      const from = V(pos.x + dir.x * (d + .5), pos.y - HANG, pos.z + dir.z * (d + .5)); if (this.ray(t1.set(pos.x, pos.y + 1, pos.z), dir, d + .5, { terrain: false })) return null;
      const L = this.ledge(from, dir.clone().negate(), HANG - 1, HANG + .35, { depths: [.55, .75, 1] }); return L && L.item && this.free(L.hang, .22, 1.7, .1, .1) ? L : null; }
    return null;
  }

  /** corrects a jump so that it ends on a roof, a wall top or a beam. v0: launch velocity. -> corrected horizontal velocity or null */
  aim(pos, v0, gUp, gDown) {
    const sp = Math.hypot(v0.x, v0.z); if (sp < 3) return null; const dir = V(v0.x / sp, 0, v0.z / sp);
    const fly = (d, s) => { let t = 0; const p = pos.clone(); let vy = v0.y; while (t < 1.6) { const h = .05; t += h; const q = p.clone(); vy -= (vy > 0 ? gUp : gDown) * h; p.x += d.x * s * h; p.z += d.z * s * h; p.y += vy * h; t3.subVectors(p, q); const l = t3.length(), r = this.ray(q, t3.divideScalar(l), l, SOLID); if (r) return r; if (p.y < pos.y - 7) return null; } return null; };
    const good = r => r && r.item && r.normal.y > WALKABLE && r.point.y > this.H(r.point.x, r.point.z) + 1.2 && r.point.distanceTo(pos) > 1.6;
    const under = this.H(pos.x + dir.x * 2.5, pos.z + dir.z * 2.5); if (pos.y - under < 1.5) return null; if (good(fly(dir, sp))) return null;
    for (const a of [0, .1, -.1, .2, -.2, .32, -.32]) for (const k of [1, 1.12, .86, 1.24]) { if (!a && k === 1) continue; const d = turn(dir, a), r = fly(d, sp * k); if (good(r)) return d.multiplyScalar(Math.min(sp * k, 8.6)); }
    return null;
  }
}

/** what is under the feet: snow wood stone tatami tile water straw */
export function surfaceOf(G, pos, hit, room) {
  const W = G.world; if (pos.y < W.water - .06) return 'water'; const it = hit?.item; if (!it) return W.sample(pos.x, pos.z, 1) > .45 ? 'stone' : 'snow'; const k = it.kind ?? '', f = CATALOG[k]?.file;
  if (f === 'houses' || f === 'landmarks') { if (/bridge/.test(k)) return 'wood'; if (/torii/.test(k)) return hit.point.y - it.box.min.y < 1.2 ? 'stone' : 'wood'; if (room) return hit.point.y < room.center.y - room.half.y * .35 ? 'tatami' : 'wood'; return hit.normal.y > .985 || hit.point.y - it.box.min.y < 2 ? 'wood' : 'tile'; }
  if (/^(wall_|gate)/.test(k)) return 'tile'; if (/lantern|steps|stepstone|well|jizo/.test(k)) return 'stone'; if (/hay|sacks|dummy/.test(k)) return 'straw'; if (/snowpile/.test(k)) return 'snow'; if (f === 'rocks') return hit.normal.y > .75 ? 'snow' : 'stone'; return 'wood';
}
/** what the hands are holding */
export const wallSurface = it => { const k = it?.kind ?? ''; return !it || CATALOG[k]?.file === 'rocks' || /stone|steps|well|jizo|storehouse/.test(k) ? 'stone' : 'wood'; };
