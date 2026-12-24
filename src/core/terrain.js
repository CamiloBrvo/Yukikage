// The ground: reads field.bin, builds the terrain meshes with distance LOD, and answers questions about rivers and the edge of the walk.
// Near the lens 64 m chunks at 1 or 2 m, everything further than ~112 m in 256 m tiles at 4 m. Every mesh hangs a skirt down to the lowest point a coarser neighbour can have, so no crack opens.
import * as THREE from 'three';
import { terrainMaterial } from '../render/materials.js';

/** field.bin -> interleaved Float32Array(n*n*4): height, path, snow depth, forest floor. Version 2 ("YKF2": 16-bit heights, 8-bit masks, planar) or the raw floats of version 1 */
export function decodeField(buf) {
  const v = new DataView(buf); if (buf.byteLength < 32 || v.getUint32(0) !== 0x594b4632) return new Float32Array(buf);
  const n = v.getUint32(4, true), h0 = v.getFloat32(12, true), step = v.getFloat32(16, true), N = n * n, h = new Uint16Array(buf, 32, N), a = new Uint8Array(buf, 32 + N * 2, N), b = new Uint8Array(buf, 32 + N * 3, N), c = new Uint8Array(buf, 32 + N * 4, N), f = new Float32Array(N * 4), k = 1 / 255;
  for (let i = 0, j = 0; i < N; i++, j += 4) { f[j] = h0 + h[i] * step; f[j + 1] = a[i] * k; f[j + 2] = b[i] * k; f[j + 3] = c[i] * k; } return f;
}

const SIDE = [[-4, 0], [4, 0], [0, -4], [0, 4], [-3, -3], [3, 3], [-3, 3], [3, -3]], C = 64, T = 4, NEAR = 40, MID = 112, HYS = 8, DROP = 170;   // cells per chunk, chunks per tile side; metres: 1 m cells, 2 m cells, hysteresis, forget 1 m meshes

export function buildTerrain(W, scene) {
  const { N, S, field } = W, cell = S / (N - 1), n = Math.floor((N - 1) / C), mat = terrainMaterial(W), root = W.terrain = new THREE.Group(), index = {}; root.name = 'terrain'; scene.add(root); W.chunks = [];
  const H = (i, j) => field[((j < 0 ? 0 : j > N - 1 ? N - 1 : j) * N + (i < 0 ? 0 : i > N - 1 ? N - 1 : i)) * 4];
  const topology = w => { if (index[w]) return index[w]; const a = new Uint16Array((w - 1) * (w - 1) * 6); let k = 0; for (let b = 0; b < w - 1; b++) for (let c = 0; c < w - 1; c++) { const q = b * w + c; if ((c + b) & 1) { a[k++] = q; a[k++] = q + w; a[k++] = q + 1; a[k++] = q + 1; a[k++] = q + w; a[k++] = q + w + 1; } else { a[k++] = q; a[k++] = q + w; a[k++] = q + w + 1; a[k++] = q; a[k++] = q + w + 1; a[k++] = q + 1; } } return index[w] = new THREE.BufferAttribute(a, 1); };
  /** near meshes: every cell is folded along its flatter diagonal, so edges of rock and banks run clean instead of as a saw */
  const fold = (w, pos) => { const a = new Uint16Array((w - 1) * (w - 1) * 6); let k = 0; const y = q => pos[q * 3 + 1]; for (let b = 0; b < w - 1; b++) for (let c = 0; c < w - 1; c++) { const q = b * w + c; if (Math.abs(y(q) - y(q + w + 1)) > Math.abs(y(q + 1) - y(q + w))) { a[k++] = q; a[k++] = q + w; a[k++] = q + 1; a[k++] = q + 1; a[k++] = q + w; a[k++] = q + w + 1; } else { a[k++] = q; a[k++] = q + w; a[k++] = q + w + 1; a[k++] = q; a[k++] = q + w + 1; a[k++] = q + 1; } } return new THREE.BufferAttribute(a, 1); };
  /** a square of cells from grid corner (i0, j0), `span` cells wide, one vertex every st cells */
  const build = (i0, j0, span, st) => {
    const m = span / st, w = m + 3, pos = new Float32Array(w * w * 3), nor = new Float32Array(w * w * 3), col = new Uint8Array(w * w * 4), r = 8; let p = 0, q = 0;
    for (let b = -1; b <= m + 1; b++) for (let a = -1; a <= m + 1; a++) {
      const sa = a < 0 || a > m, sb = b < 0 || b > m, i = i0 + Math.min(Math.max(a, 0), m) * st, j = j0 + Math.min(Math.max(b, 0), m) * st; let y = H(i, j);
      if (sa || sb) { let lo = y; for (let e = -r; e <= r; e++) lo = Math.min(lo, sa ? H(i, j + e) : lo, sb ? H(i + e, j) : lo); y = lo - 1 - st; }
      pos[p] = i * cell - S / 2; pos[p + 1] = y; pos[p + 2] = j * cell - S / 2; let nx, nz, ny = 2 * cell; if (st < 4) { nx = H(i - 1, j) - H(i + 1, j); nz = H(i, j - 1) - H(i, j + 1); } else { nx = (H(i - 4, j - 2) + H(i - 4, j + 2) - H(i + 4, j - 2) - H(i + 4, j + 2)) / 2; nz = (H(i - 2, j - 4) + H(i + 2, j - 4) - H(i - 2, j + 4) - H(i + 2, j + 4)) / 2; ny = 8 * cell; }      // far: the mean slope around the vertex, or a narrow ledge flickers between snow and rock
      let bare = false; if (st > 3) { let e = 0, sx = 0, sz = 0; for (const [u, v] of SIDE) { const gx = (H(i + u - 1, j + v) - H(i + u + 1, j + v)) / 2, gz = (H(i + u, j + v - 1) - H(i + u, j + v + 1)) / 2; if (gx * gx + gz * gz > .8) { e++; sx += gx; sz += gz; } } if (e > 3) { bare = true; nx = sx / e; nz = sz / e; ny = cell; } }      // a shelf too narrow for this mesh reads as part of its cliff
      const l = 1 / Math.hypot(nx, ny, nz); nor[p] = nx * l; nor[p + 1] = ny * l; nor[p + 2] = nz * l; p += 3;
      const k = (Math.min(j, N - 1) * N + Math.min(i, N - 1)) * 4; col[q++] = bare ? 0 : field[k + 1] * 255 + .5; col[q++] = field[k + 2] * 255 + .5; col[q++] = field[k + 3] * 255 + .5; col[q++] = 255;
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 4, true)); g.setIndex(st < 4 ? fold(w, pos) : topology(w)); g.computeBoundingSphere(); return g;
  };
  const mesh = (g, shadow) => { const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.castShadow = shadow; m.renderOrder = 10; m.matrixAutoUpdate = false; root.add(m); return m; }, empty = new THREE.BufferGeometry(); empty.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)); empty.setIndex([]); empty.boundingSphere = new THREE.Sphere();
  // ---- far tiles, then the chunks. The ones in the middle get their 4 m mesh at once: the shelter map of the renderer is baked from W.chunks before the first frame
  const tiles = [], nt = Math.ceil(n / T); for (let j = 0; j < nt; j++) for (let i = 0; i < nt; i++) { const t = { mesh: mesh(build(i * T * C, j * T * C, T * C, 4), false), chunks: [], far: true }; tiles.push(t); }
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const cx = (i + .5) * C * cell - S / 2, cz = (j + .5) * C * cell - S / 2, c = { cx, cz, i, j, st: 0, want: 4, d: 0, geo: {}, mesh: mesh(empty, true), tile: tiles[Math.floor(j / T) * nt + Math.floor(i / T)], update() {} }; c.mesh.visible = false; W.chunks.push(c); c.tile.chunks.push(c);
    if (Math.max(Math.abs(cx), Math.abs(cz)) < 256) set(c, 4);      // c.update: hook, called after every change of mesh
  }
  function set(c, st) { c.mesh.geometry = c.geo[st] ??= build(c.i * C, c.j * C, C, st); c.st = st; c.update(); }
  const queue = [], half = C * cell / 2;
  /** picks the density of every chunk; at most two new meshes a frame, the nearest first */
  W.updateTerrain = (eye, budget = 2) => {
    queue.length = 0;
    for (const c of W.chunks) { const d = c.d = Math.max(Math.abs(eye.x - c.cx), Math.abs(eye.z - c.cz)) - half, w = c.want; c.want = d < NEAR + (w === 1 ? HYS : 0) ? 1 : d < MID + (w <= 2 ? HYS : 0) ? 2 : 4; if (d > DROP && c.geo[1] && c.st !== 1) { c.geo[1].dispose(); delete c.geo[1]; } }
    for (const t of tiles) { t.far = true; for (const c of t.chunks) if (c.want < 4) { t.far = false; break; } }
    for (const c of W.chunks) if (!c.tile.far || c.st === 1) { if (c.st === c.want) continue; if (c.geo[c.want]) set(c, c.want); else queue.push(c); }
    if (queue.length) { queue.sort((a, b) => (a.st ? 0 : -1e4) - (b.st ? 0 : -1e4) + a.d - b.d); for (let k = 0; k < queue.length && k < budget; k++) set(queue[k], queue[k].want); }
    for (const t of tiles) { const show = t.far || t.chunks.some(c => !c.st); t.mesh.visible = show; for (const c of t.chunks) c.mesh.visible = !show; }                 // the tile stays until all its chunks are ready
  };
  waterways(W); return root;
}

/** W.wetAt(x, z): height of the river surface there, or null. W.flowAt: { y, speed, dx, dz, edge } (edge = metres inside the bank). W.limitAt(x, z): how far from the centre one may walk in this direction */
function waterways(W) {
  const cells = new Map(), K = (a, b) => a * 4096 + b, R = W.layout.rivers ?? [], play = W.layout.play;
  for (const r of R) for (let i = 1; i < r.pts.length; i++) { const a = r.pts[i - 1], b = r.pts[i], s = [a, b], w = Math.max(a[3], b[3]) + 1; for (let u = Math.floor((Math.min(a[0], b[0]) - w) / 8); u <= Math.floor((Math.max(a[0], b[0]) + w) / 8); u++) for (let v = Math.floor((Math.min(a[1], b[1]) - w) / 8); v <= Math.floor((Math.max(a[1], b[1]) + w) / 8); v++) (cells.get(K(u + 512, v + 512)) ?? cells.set(K(u + 512, v + 512), []).get(K(u + 512, v + 512))).push(s); }
  W.flowAt = (x, z) => { const l = cells.get(K(Math.floor(x / 8) + 512, Math.floor(z / 8) + 512)); if (!l) return null; let best = null, e = 0; for (const [a, b] of l) { const dx = b[0] - a[0], dz = b[1] - a[1], q = dx * dx + dz * dz || 1, t = Math.min(1, Math.max(0, ((x - a[0]) * dx + (z - a[1]) * dz) / q)), d = a[3] + (b[3] - a[3]) * t - Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t); if (d > e) { e = d; const n = Math.sqrt(q); best = { y: a[2] + (b[2] - a[2]) * t, speed: a[4] ?? 1, dx: dx / n, dz: dz / n, edge: d }; } } return best; };
  W.wetAt = (x, z) => W.flowAt(x, z)?.y ?? null;
  W.limitAt = (x, z) => { if (!play?.length) return W.S / 2 - 40; const a = (Math.atan2(x, -z) * 180 / Math.PI + 360) % 360; let i = 0; while (i < play.length - 1 && play[i + 1][0] <= a) i++; const [a0, r0] = play[i], [a1, r1] = play[(i + 1) % play.length], w = ((a1 - a0 + 360) % 360) || 360; return r0 + (r1 - r0) * Math.min(1, (a - a0) / w); };
}
