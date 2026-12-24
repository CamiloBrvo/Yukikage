// The maps seen from above (roof shelter, lamps, rooms) cover AREA metres. In the 1024 m world they are a window that follows the hero: this file moves it.
// The shelter map is drawn again off screen over a few frames (one step a frame), then all three maps and U.uAreaC change together, so that nothing on screen ever reads an old map at a new place.
import * as THREE from 'three';
import { U, AREA } from './materials.js';
const N = 2048, SNAP = 32, STRIPS = 8, TREE = /^(pine|cedar|bare|maple|persimmon|plum|bamboo)/, SKIP = /^(door:|bush|shrub|berries|grass|reeds|flower|fern|lantern_(red|white)|stepstone|pebbles|nobori|fence)/;
const target = () => new THREE.WebGLRenderTarget(N, N, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }), MAX = { depthTest: false, depthWrite: false, side: THREE.DoubleSide, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendEquationAlpha: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor };

/** Top-down map of the world: R = highest solid surface (roofs, ground), G = tree tops, B = R blurred over ~1.5 m (light fades softly under eaves), A = how much a tree stands over it. */
export class MapWindow {
  constructor(G, max = 88) {
    this.G = G; this.c = new THREE.Vector2(0, 0); this.max = max; this.job = null; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.at = { value: new THREE.Vector2() }; const P = 'varying float y; uniform vec2 uAt;', solid = tree => new THREE.ShaderMaterial({ ...MAX, uniforms: { uAt: this.at }, vertexShader: `${P} void main(){ vec4 p = instanceMatrix*vec4(position,1.); y = p.y; gl_Position = vec4((p.xz-uAt)/${AREA / 2}., 0., 1.); }`, fragmentShader: `${P} void main(){ gl_FragColor = ${tree ? 'vec4(-99.,y,0.,1.)' : 'vec4(y,-99.,0.,1.)'}; }` });
    const mats = [solid(false), solid(true)], W = G.world, quad = m => { const s = new THREE.Scene(), o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); o.frustumCulled = false; s.add(o); s.matrixAutoUpdate = false; return s; }; this.scene = new THREE.Scene(); this.list = [];
    for (const p of W.pools) { if (SKIP.test(p.name)) continue; const im = new THREE.InstancedBufferAttribute(new Float32Array(p.n * 16), 16), tree = TREE.test(p.name), o = p.lods.at(-1).meshes.map(m => { const g = new THREE.BufferGeometry(); g.setAttribute('position', m.geometry.attributes.position); if (m.geometry.index) g.setIndex(m.geometry.index); const q = new THREE.InstancedMesh(g, mats[+tree], p.n); q.instanceMatrix = im; q.frustumCulled = false; this.scene.add(q); return q; }); this.list.push({ p, im, o }); }
    const V = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy,0.,1.); }'; this.ground = quad(new THREE.ShaderMaterial({ depthTest: false, uniforms: { uAt: this.at, g: U.tGround, n: U.uGroundN }, vertexShader: V, fragmentShader: `varying vec2 u; uniform vec2 uAt, n; uniform sampler2D g; void main(){ vec2 w = clamp(((u-.5)*${AREA}.+uAt)/n.y+.5,0.,1.); gl_FragColor = vec4(texture2D(g,(w*(n.x-1.)+.5)/n.x).r,-99.,0.,1.); }` }));
    this.src = { value: null }; this.blur = quad(new THREE.ShaderMaterial({ depthTest: false, uniforms: { t: this.src }, vertexShader: V, fragmentShader: `varying vec2 u; uniform sampler2D t; void main(){ vec4 c = texture2D(t,u); float s = 0., w = 0., g = 0.; for(int y=-3;y<=3;y++) for(int x=-3;x<=3;x++){ float k = exp(-float(x*x+y*y)*.16); s += texture2D(t,u+vec2(x,y)*1.25/${N}.).r*k; vec2 h = texture2D(t,u+vec2(x,y)*3.1/${N}.).rg; g += clamp((h.g-c.r-1.)*.4,0.,1.)*k; w += k; } gl_FragColor = vec4(c.rg,s/w,g/w); }` }));
  }
  draw(scene, rt, clear) { const r = this.G.renderer, t = r.getRenderTarget(), ac = r.autoClear, au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.autoClear = false; r.setRenderTarget(rt); r.render(scene, this.cam); r.setRenderTarget(t); r.autoClear = ac; r.shadowMap.autoUpdate = au; }
  /** starts drawing the maps around (x, z) */
  start(x, z) {
    const a = this.at.value.set(x, z), h = AREA / 2 + 4; for (const { p, im, o } of this.list) { let n = 0; for (let i = 0; i < p.n; i++) { const S = p.sph, r = S[i * 4 + 3]; if (Math.abs(S[i * 4] - x) > h + r || Math.abs(S[i * 4 + 2] - z) > h + r || S[i * 4 + 1] < -900) continue; for (let k = 0; k < 16; k++) im.array[n * 16 + k] = p.mat[i * 16 + k]; n++; } for (const q of o) { q.count = n; q.visible = n > 0; } if (n) { im.clearUpdateRanges(); im.addUpdateRange(0, n * 16); im.needsUpdate = true; } }
    this.job = { x: a.x, z: a.y, k: 0, raw: target(), out: target() };
  }
  /** one step of the work; true when the new maps are in use */
  step() {
    const j = this.job; if (!j) return false; if (j.k === 0) this.draw(this.ground, j.raw); else if (j.k === 1) this.draw(this.scene, j.raw); else { const i = j.k - 2, h = N / STRIPS; this.src.value = j.raw.texture; j.out.scissorTest = true; j.out.scissor.set(0, i * h, N, h); this.draw(this.blur, j.out); }
    if (++j.k < STRIPS + 2) return false; this.job = null; j.out.scissorTest = false; j.raw.dispose(); this.src.value = null; const old = this.rt; this.rt = j.out; U.tOcc.value = j.out.texture; U.uAreaC.value.set(j.x, j.z); this.c.set(j.x, j.z); old?.dispose(); this.G.render?.lights.move(); return true;
  }
  now(x, z) { if (this.job) { this.job.raw.dispose(); this.job.out.dispose(); } this.start(Math.round(x / SNAP) * SNAP, Math.round(z / SNAP) * SNAP); while (!this.step()); }
  update(p) {
    const d = Math.max(Math.abs(p.x - this.c.x), Math.abs(p.z - this.c.y)); if (d > AREA / 2 - 50) return this.now(p.x, p.z);                // carried far away at once: no time for steps
    if (this.job) this.step(); else if (d > this.max) this.start(Math.round(p.x / SNAP) * SNAP, Math.round(p.z / SNAP) * SNAP);
  }
}
