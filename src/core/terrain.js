// The ground: reads field.bin, builds the terrain meshes with distance LOD, and answers questions about rivers and the edge of the walk.
// Near the lens 64 m chunks at 1 or 2 m, everything further than ~112 m in 256 m tiles at 4 m. Every mesh hangs a skirt down to the lowest point a coarser neighbour can have, so no crack opens.
import * as THREE from 'three';
import { terrainMaterial } from '../render/materials.js';
import { buildBeacons } from './beacons.js';

/** field.bin -> interleaved Float32Array(n*n*4): height, path, snow depth, forest floor. Version 2 ("YKF2": 16-bit heights, 8-bit masks, planar) or the raw floats of version 1 */
export function decodeField(buf) {
  const v = new DataView(buf); if (buf.byteLength < 32 || v.getUint32(0) !== 0x594b4632) return new Float32Array(buf);
  const n = v.getUint32(4, true), h0 = v.getFloat32(12, true), step = v.getFloat32(16, true), N = n * n, h = new Uint16Array(buf, 32, N), a = new Uint8Array(buf, 32 + N * 2, N), b = new Uint8Array(buf, 32 + N * 3, N), c = new Uint8Array(buf, 32 + N * 4, N), f = new Float32Array(N * 4), k = 1 / 255;
  for (let i = 0, j = 0; i < N; i++, j += 4) { f[j] = h0 + h[i] * step; f[j + 1] = a[i] * k; f[j + 2] = b[i] * k; f[j + 3] = c[i] * k; } return f;
}

const SIDE = [[-4, 0], [4, 0], [0, -4], [0, 4], [-3, -3], [3, 3], [-3, 3], [3, -3]], C = 64, T = 4, NEAR = 40, MID = 112, HYS = 8, DROP = 170;   // cells per chunk, chunks per tile side; metres: 1 m cells, 2 m cells, hysteresis, forget 1 m meshes

export function buildTerrain(W, scene) {
  const { N, S, field } = W, cell = S / (N - 1), n = Math.floor((N - 1) / C), mat = rocky(terrainMaterial(W)), root = W.terrain = new THREE.Group(), index = {}; root.name = 'terrain'; scene.add(root); W.chunks = [];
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
    if (!W.beacons && W.objects.length) buildBeacons(W, root);
    queue.length = 0;
    for (const c of W.chunks) { const d = c.d = Math.max(Math.abs(eye.x - c.cx), Math.abs(eye.z - c.cz)) - half, w = c.want; c.want = d < NEAR + (w === 1 ? HYS : 0) ? 1 : d < MID + (w <= 2 ? HYS : 0) ? 2 : 4; if (d > DROP && c.geo[1] && c.st !== 1) { c.geo[1].dispose(); delete c.geo[1]; } }
    for (const t of tiles) { t.far = true; for (const c of t.chunks) if (c.want < 4) { t.far = false; break; } }
    for (const c of W.chunks) if (!c.tile.far || c.st === 1) { if (c.st === c.want) continue; if (c.geo[c.want]) set(c, c.want); else queue.push(c); }
    if (queue.length) { queue.sort((a, b) => (a.st ? 0 : -1e4) - (b.st ? 0 : -1e4) + a.d - b.d); for (let k = 0; k < queue.length && k < budget; k++) set(queue[k], queue[k].want); }
    for (const t of tiles) { const show = t.far || t.chunks.some(c => !c.st); t.mesh.visible = show; for (const c of t.chunks) c.mesh.visible = !show; }                 // the tile stays until all its chunks are ready
  };
  waterways(W); return root;
}

/** Bare rock of the ground, on top of the terrain shader of materials.js (its rock block is replaced when it is found, otherwise the ground stays as it was):
 *  projected by the slope of the face itself, so that nothing is drawn out on walls; beds and big blocks with dark joints; colour that changes over 15 to 40 m; snow on the beds */
const ROCK = /* glsl */`vec3 rT = vec3(0.); float rK = 0.; vec2 rq = q, rgx = gx, rgy = gy;
if (rM > 0.) { vec3 fN = normalize(cross(px,py)); fN *= sign(dot(fN,gN)+1e-6); vec3 pN = normalize(mix(gN,fN,.65)), bw = pow(abs(pN), vec3(6.)); bw.y *= smoothstep(.55,.80,fN.y); bw /= bw.x+bw.y+bw.z+1e-5; float steep = 1.-smoothstep(.45,.75,pN.y); mid = mix(mid, vnoise(vec2(q.x-q.y,vWPos.y*1.5)*.8)*.6+vnoise(vec2(q.x+q.y*.7,vWPos.y*1.3+4.)*2.4)*.4, steep*rM);      // on walls the noise runs over the face, not down it
  float k = .13; vec3 p3 = vWPos*k, dx = px*k, dy = py*k; vec4 c = vec4(0.), n = vec4(0.); vec2 nx = vec2(0.), nz = vec2(0.);
  if (bw.x > .01) { c += textureGrad(tGC,vec3(p3.zy,3.),dx.zy,dy.zy)*bw.x; vec4 s = textureGrad(tGN,vec3(p3.zy,3.),dx.zy,dy.zy); n += s*bw.x; nx = s.xy*2.-1.; }
  if (bw.y > .01) { c += textureGrad(tGC,vec3(p3.xz,3.),dx.xz,dy.xz)*bw.y; n += textureGrad(tGN,vec3(p3.xz,3.),dx.xz,dy.xz)*bw.y; }
  if (bw.z > .01) { c += textureGrad(tGC,vec3(p3.xy+.43,3.),dx.xy,dy.xy)*bw.z; vec4 s = textureGrad(tGN,vec3(p3.xy+.43,3.),dx.xy,dy.xy); n += s*bw.z; nz = s.xy*2.-1.; }
  float k3 = .027; vec2 r3 = vec2(k3)/k; vec3 c3 = textureGrad(tGC,vec3((p3.zy*r3).yx+.31,3.),(dx.zy*r3).yx,(dy.zy*r3).yx).rgb*(bw.x+bw.y*.5)+textureGrad(tGC,vec3((p3.xy*r3).yx+.17,3.),(dx.xy*r3).yx,(dy.xy*r3).yx).rgb*(bw.z+bw.y*.5); c.rgb = mix(c.rgb, c.rgb*c3*7.5, .60);
  // beds and blocks: a leaning lattice, each bed shifted against the one below, its lines bent by slow noise
  vec3 wv = vec3(vnoise(q*.13+vWPos.y*.05), vnoise(q*.085+17.), vnoise(q.yx*.12+vWPos.y*.06+5.))-.5, P2 = vec3(q.x*.83-q.y*.56, vWPos.y+q.x*.10+q.y*.06, q.x*.56+q.y*.83)+wv*vec3(3.4,5.,3.4); vec3 aN = vec3(pN.x*.83-pN.z*.56, pN.y, pN.x*.56+pN.z*.83);
  float far = smoothstep(150.,50.,dc), wob = (mid-.5)*.5; vec3 tone = vec3(1.); float jn = 0., led = 0.; vec3 tl = vec3(0.);
  for (int o = 0; o < 2; o++) { vec3 sz = o == 0 ? vec3(7.5,4.2,6.5) : vec3(2.5,1.35,2.2); if (o == 1 && dc > 60.) break; float ly = floor(P2.y/sz.y+wob*.25), sf = h21(vec2(ly,3.7+float(o))); vec3 g3 = P2/sz+vec3(sf*3.1,wob*.25,sf*5.3)+wob*vec3(.12,0.,.12), id = floor(g3), f3 = fract(g3), e3 = min(f3,1.-f3)*sz; float hs = h21(id.xz+id.y*17.3), hs2 = h21(id.zx+id.y*7.1+2.); vec3 see = 1.-aN*aN;
    float wdt = (o == 0 ? .11 : .045)*(.4+1.3*mid)+dc*.0013, a = o == 0 ? far : smoothstep(60.,22.,dc)*.75; vec3 j3 = smoothstep(vec3(wdt),vec3(wdt*.15),e3)*see*step(vec3(.12,.0,.25),vec3(hs,1.,hs2)); float j = max(j3.y,max(j3.x,j3.z)*.85)*a; jn = max(jn,j); tone *= 1.+(hs-.5)*(o == 0 ? .34 : .30)*max(a,.25); tl += (vec3(hs,hs2,h21(vec2(hs,hs2)))-.5)*(o == 0 ? .34 : .42)*a;
    if (o == 0) led = smoothstep(.15+1.5*vnoise(q*.42+id.y*5.3)*hs2, .03, f3.y*sz.y)*see.y*a*smoothstep(.40,.66,vnoise(q*.23+id.y*3.1)*.7+mid*.35); }
  float reg = vnoise(q*.031+vWPos.y*.012), reg2 = vnoise(q*.062+vWPos.y*.03+31.); vec3 hue = mix(vec3(.80,.90,1.06), vec3(1.20,1.07,.90), smoothstep(.30,.72,reg))*(.72+.56*reg2); hue = mix(hue, hue*vec3(.86,1.,.78), smoothstep(.62,.80,vnoise(q*.21+vWPos.y*.17+8.))*.5); float drip = smoothstep(.60,.86, vnoise(vec2(q.x+q.y,q.x-q.y)*.55+vWPos.y*.035))*steep;      // iron and lichen, dark wet runs
  c.rgb *= hue*tone*(1.-.72*jn)*(1.-.34*drip); base = mix(base,c.rgb*(.80+.45*big),rM); bh = mix(bh,c.a*(1.-.6*jn),rM); bN = mix(bN,vec3(mix(n.xy,vec2(.5),steep),n.w),rM); bR = mix(bR,n.z*(1.-.25*drip),rM);
  rT = (bw.x*vec3(0.,-nx.y,nx.x)+bw.z*vec3(nz.x,-nz.y,0.))*.95*steep+tl*steep; rT -= pN*dot(rT,pN); rK = rM; if (bw.y < .5) { if (bw.x > bw.z) { rq = vWPos.zy; rgx = px.zy; rgy = py.zy; } else { rq = vWPos.xy; rgx = px.xy; rgy = py.xy; } } float sl2 = mix(slope, max(slope,1.-fN.y), .6);
  cov -= smoothstep(.26,.62,sl2+(c.g-.12)*.8+(n.w-.6)*.10+(reg2-.5)*.10)*1.1*(1.-.25*uSnow); cov += led*rM*(.95+.35*uSnow)*smoothstep(.98,.70,sl2)*sh.x; }
`;
function rocky(m) {
  const old = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = (s, r) => { old.call(m, s, r); const f = s.fragmentShader, a = f.indexOf('if (rM > 0.) {'), b = f.indexOf('\ncov = cov*mix(', a), c = f.indexOf('normal = normalize((viewMatrix*vec4(wN,0.)).xyz);', b);
    if (a < 0 || b < 0 || c < 0) return console.info('[terrain] the rock block of the ground shader has changed, plain rock is kept'); s.fragmentShader = f.slice(0, a) + ROCK + f.slice(b + 1, c).replace('TG(tDet,q,3.1,1.)', 'textureGrad(tDet, vec3(rq*3.1,1.), rgx*3.1, rgy*3.1)') + 'if (rK > 0.) wN = normalize(wN+rT*rK*(1.-sM));\n' + f.slice(c); };
  m.customProgramCacheKey = () => key.call(m) + '|rock2'; return m;
}

/** W.wetAt(x, z): height of the river surface there, or null. W.flowAt: { y, speed, dx, dz, edge } (edge = metres inside the bank). W.limitAt(x, z): how far from the centre one may walk in this direction */
function waterways(W) {
  const cells = new Map(), K = (a, b) => a * 4096 + b, R = W.layout.rivers ?? [], play = W.layout.play;
  for (const r of R) for (let i = 1; i < r.pts.length; i++) { const a = r.pts[i - 1], b = r.pts[i], s = [a, b], w = Math.max(a[3], b[3]) + 1; for (let u = Math.floor((Math.min(a[0], b[0]) - w) / 8); u <= Math.floor((Math.max(a[0], b[0]) + w) / 8); u++) for (let v = Math.floor((Math.min(a[1], b[1]) - w) / 8); v <= Math.floor((Math.max(a[1], b[1]) + w) / 8); v++) (cells.get(K(u + 512, v + 512)) ?? cells.set(K(u + 512, v + 512), []).get(K(u + 512, v + 512))).push(s); }
  W.flowAt = (x, z) => { const l = cells.get(K(Math.floor(x / 8) + 512, Math.floor(z / 8) + 512)); if (!l) return null; let best = null, e = 0; for (const [a, b] of l) { const dx = b[0] - a[0], dz = b[1] - a[1], q = dx * dx + dz * dz || 1, t = Math.min(1, Math.max(0, ((x - a[0]) * dx + (z - a[1]) * dz) / q)), d = a[3] + (b[3] - a[3]) * t - Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t); if (d > e) { e = d; const n = Math.sqrt(q); best = { y: a[2] + (b[2] - a[2]) * t, speed: a[4] ?? 1, dx: dx / n, dz: dz / n, edge: d }; } } return best; };
  W.wetAt = (x, z) => W.flowAt(x, z)?.y ?? null;
  W.limitAt = (x, z) => { if (!play?.length) return W.S / 2 - 40; const a = (Math.atan2(x, -z) * 180 / Math.PI + 360) % 360; let i = 0; while (i < play.length - 1 && play[i + 1][0] <= a) i++; const [a0, r0] = play[i], [a1, r1] = play[(i + 1) % play.length], w = ((a1 - a0 + 360) % 360) || 360; return r0 + (r1 - r0) * Math.min(1, (a - a0) / w); };
}
