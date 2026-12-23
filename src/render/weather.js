// Weather: natural spells with smooth changes, falling snow sheltered by the real roofs, snow that settles and melts.
import * as THREE from 'three';
import { U, AREA, NOISE, ATMO, LAMPS } from './materials.js';
const { damp, clamp } = THREE.MathUtils;
//            cloud, fog density, haze, sun dimming, falling snow, wind
export const MOODS = {
  clear: { cloud: .12, fog: .0019, haze: .12, sun: 0, snow: 0, wind: .22 }, cloudy: { cloud: .72, fog: .0022, haze: .30, sun: .55, snow: 0, wind: .35 }, mist: { cloud: .55, fog: .0105, haze: .85, sun: .55, snow: 0, wind: .10 },
  snow: { cloud: .86, fog: .0052, haze: .62, sun: .72, snow: .62, wind: .30 }, blizzard: { cloud: 1, fog: .021, haze: 1, sun: .95, snow: 1, wind: 1 } };
/* [next mood, weight] and length of a spell in seconds. Snow or blizzard ~ 37 % of the time (see tools/render-weather.mjs) */
export const NEXT = { clear: [['cloudy', .62], ['mist', .2], ['snow', .18]], cloudy: [['snow', .62], ['clear', .28], ['mist', .1]], mist: [['snow', .38], ['clear', .62]], snow: [['clear', .4], ['cloudy', .3], ['blizzard', .16], ['mist', .14]], blizzard: [['snow', .7], ['cloudy', .3]] };
export const SPELL = { clear: [170, 330], cloudy: [70, 150], mist: [90, 170], snow: [120, 290], blizzard: [80, 140] };
export const pick = (from, r = Math.random) => { let k = r(); for (const [n, w] of NEXT[from]) if ((k -= w) <= 0) return n; return NEXT[from][0][0]; };
export const spell = (n, r = Math.random) => SPELL[n][0] + (SPELL[n][1] - SPELL[n][0]) * r();

export class Weather {
  constructor(G, overlay) {
    this.G = G; this.name = 'clear'; this.v = { ...MOODS.clear }; this.auto = true; this.timer = 100; this.t = 0; this.fall = 0; this.drift = new THREE.Vector2(); this.sheltered = 0;
    const u = this.u = { uTime: U.uTime, uC: { value: new THREE.Vector3() }, uFall: { value: 0 }, uDrift: { value: this.drift }, uK: { value: 0 }, uWindK: { value: 0 }, tOcc: U.tOcc, tDepth: { value: null }, uNF: { value: new THREE.Vector2() }, uRes: { value: new THREE.Vector2(1, 1) }, tLA: U.tLA, tLB: U.tLB, uLampK: U.uLampK, uFlick: U.uFlick, uFogCol: U.uFogCol, uFogHi: U.uFogHi, uFogSun: U.uFogSun, uFogP: U.uFogP, uSunDir: U.uSunDir, uSky: U.uSky, uSunCol: U.uSunCol, uPx: { value: 1 / 800 } };
    const flakes = (n, box, size, vel, near, far, alpha) => { const g = new THREE.InstancedBufferGeometry(), pl = new THREE.PlaneGeometry(2, 2); g.index = pl.index; g.setAttribute('position', pl.attributes.position); const a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random(); g.setAttribute('s', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = 0;
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, defines: { BOX: `vec3(${box.map(v => v.toFixed(1))})`, SIZE: size.toFixed(4), VEL: vel.toFixed(2), NEAR: near.toFixed(2), FAR: far.toFixed(1), ALPHA: alpha.toFixed(2) },
        vertexShader: /* glsl */`${NOISE}${ATMO}${LAMPS} attribute vec4 s; uniform float uTime, uFall, uWindK, uPx, uK; uniform vec3 uC, uSky, uSunCol; uniform vec2 uDrift; uniform sampler2D tOcc; varying vec2 q; varying float vA, vZ, vB; varying vec3 c;
          void main(){ vec3 B = BOX; float sp = .7+s.w*.6; vec3 w = s.xyz*B; w.y -= uFall*sp*VEL; w.xz += uDrift*(.75+.5*s.w) + vec2(sin(uTime*.9+s.x*40.)+.5*sin(uTime*2.1+s.y*60.), cos(uTime*.7+s.z*50.))*(.22+.28*s.w); w = mod(w-uC+B*.5,B)+uC-B*.5;
            vec2 o = texture2D(tOcc, w.xz/${AREA}.+.5).rg; vec3 V = w-cameraPosition; float d = length(V), open = smoothstep(o.r+.05,o.r+.5,w.y); if (w.y < o.g-.5 && w.y > o.g-14.) open *= step(.45,s.x);
            vB = smoothstep(2.6,.7,d); float S = SIZE*(.55+s.w*s.w*.9); S = max(S, d*uPx*1.05)*(1.+vB*1.1); vA = open*smoothstep(.35,.9,d)*smoothstep(FAR,FAR*.55,d)*smoothstep(NEAR*.6,NEAR,d)*mix(1.,.30,vB)*ALPHA*min(1., SIZE*(.55+s.w*s.w*.9)/(d*uPx*.75));
            vec4 mv = viewMatrix*vec4(w,1.); vZ = -mv.z; vec3 L; float nr; vec3 lp = lampAt(w, 0., L, nr); c = uSky*1.9 + uSunCol*.20*(.6+.8*pow(max(dot(normalize(V),uSunDir),0.),4.)) + lp*.10; vec4 fg = fogAt(w); c = mix(c, fg.rgb*1.15, fg.a*.7);
            mv.xy += position.xy*S*vec2(1.,1.+uWindK*.25); q = position.xy; gl_Position = vA > .004 ? projectionMatrix*mv : vec4(2.,2.,2.,1.); }`,
        fragmentShader: /* glsl */`uniform sampler2D tDepth; uniform vec2 uNF, uRes; varying vec2 q; varying float vA, vZ, vB; varying vec3 c; void main(){ float r = length(q); if (r > 1.) discard; float d = texture2D(tDepth, gl_FragCoord.xy/uRes).r*2.-1., z = 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); gl_FragColor = vec4(c, mix(smoothstep(1.,.30,r), smoothstep(1.,.0,r), vB)*vA*clamp((z-vZ)*5.,0.,1.)); }` })); m.frustumCulled = false; m.visible = false; m.userData.max = n; overlay.add(m); return m; };
    this.near = flakes(13000, [24, 16, 24], .021, 1, .3, 13, 1); this.far = flakes(20000, [80, 30, 80], .055, 1.15, 8, 40, 1);
  }
  /** changes the weather by hand; it then lasts one normal spell */
  force(name, instant = false) { if (!MOODS[name]) return; this.go(name); if (instant) { Object.assign(this.v, MOODS[name]); U.uSnow.value = this.settled(name); this.fall = this.t = 40; } }
  settled(n) { return { clear: .42, cloudy: .5, mist: .5, snow: .8, blizzard: 1 }[n]; }
  go(n) { const old = this.name; this.name = n; this.timer = spell(n); if (old !== n) this.G.events.emit('weather', { name: n }); }
  get snow() { return clamp(this.v.snow, 0, 1); } get wind() { return clamp(this.v.wind, 0, 1); }
  update(dt, cam, sheltered) {
    this.t += dt; if (this.G.state === 'play') { this.timer -= dt; if (this.timer <= 0) this.go(pick(this.name)); } const g = MOODS[this.name], v = this.v; for (const k of ['cloud', 'haze', 'sun', 'wind']) v[k] = damp(v[k], g[k], .11, dt); v.fog = damp(v.fog, g.fog, .10, dt);
    const ready = g.snow ? clamp((v.cloud - .55) * 5, 0, 1) : 1; v.snow = Math.abs(v.snow - g.snow * ready) < .002 ? g.snow * ready : damp(v.snow, g.snow * ready, g.snow ? .12 : .2, dt);
    U.uSnowing.value = v.snow; const s = U.uSnow.value, to = v.snow > .15 ? 1 : .36; U.uSnow.value = to > s ? Math.min(to, s + dt * v.snow / 130) : Math.max(to, s - dt / 420); U.uWet.value = damp(U.uWet.value, v.snow > .1 ? .85 : .55, .02, dt); this.sheltered = damp(this.sheltered, sheltered ? 1 : 0, 2, dt);
    U.uBody.value = clamp(U.uBody.value + dt * (v.snow > .1 && !sheltered ? v.snow / 70 : sheltered ? -1 / 14 : -1 / 60), 0, .62);
    const gust = v.wind * (.75 + .35 * Math.sin(this.t * .37) + .25 * Math.sin(this.t * .91 + 2)); U.uWind.value = .25 + gust * 1.9; const sp = .25 + gust * 6.5, wd = U.uWindDir.value; this.drift.x = (this.drift.x + wd.x * sp * dt) % 8400; this.drift.y = (this.drift.y + wd.y * sp * dt) % 8400; this.fall += dt * (1.05 + v.wind * 1.6);
    const u = this.u, q = this.G.quality.snow ?? 1; u.uC.value.copy(cam.position); u.uFall.value = this.fall; u.uK.value = v.snow; u.uWindK.value = v.wind; u.uNF.value.set(cam.near, cam.far); for (const m of [this.near, this.far]) { m.visible = v.snow > .015; m.geometry.instanceCount = Math.floor(m.userData.max * Math.min(1, v.snow * 1.05) * q); }
  }
}
/** Top-down map of the world: R = highest solid surface (roofs, ground), G = tree tops. Used for falling snow, snow dusting and the light under roofs. */
export function bakeShelter(G) {
  const W = G.world, r = G.renderer, N = 2048, rt = new THREE.WebGLRenderTarget(N, N, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }), TREE = /^(pine|cedar|bare|maple|persimmon|plum|bamboo)/, SKIP = /^(bush|shrub|berries|grass|reeds|flower|fern|lantern_(red|white)|stepstone|pebbles|nobori|fence)/;
  const mat = canopy => new THREE.ShaderMaterial({ depthTest: false, side: THREE.DoubleSide, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendEquationAlpha: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: `varying float y; void main(){ vec4 p = vec4(position,1.);\n#ifdef USE_INSTANCING\np = instanceMatrix*p;\n#endif\np = modelMatrix*p; y = p.y; gl_Position = vec4(p.xz/${AREA / 2}., 0., 1.); }`, fragmentShader: `varying float y; void main(){ gl_FragColor = ${canopy ? 'vec4(-99.,y,0.,1.)' : 'vec4(y,-99.,0.,1.)'}; }` });
  for (const p of W.pools) p.fill(p.lods.length - 1); const vis = new Map(), scene = G.scene; scene.traverse(o => { if (o.isMesh) { vis.set(o, [o.visible, o.count]); o.visible = false; } }); const cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(), ac = r.autoClear, au = r.shadowMap.autoUpdate, cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fog = scene.fog; cam.layers.enableAll(); r.shadowMap.autoUpdate = false; r.autoClear = false; scene.fog = null;
  r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); const gl = r.getContext(); gl.clearBufferfv(gl.COLOR, 0, new Float32Array([-99, -99, 0, 1])); const over = [mat(false), mat(true)];
  const pass = (list, k) => { for (const o of list) o.visible = true; scene.overrideMaterial = over[k]; r.setRenderTarget(rt); r.render(scene, cam); for (const o of list) o.visible = false; };
  const meshes = f => W.pools.filter(f).flatMap(p => p.lods.at(-1).meshes), ground = W.chunks.map(c => c.mesh); for (const m of ground) { m.frustumCulled = false; }
  pass([...ground, ...meshes(p => !TREE.test(p.name) && !SKIP.test(p.name))], 0); pass(meshes(p => TREE.test(p.name)), 1);
  for (const m of ground) m.frustumCulled = true; scene.overrideMaterial = null; scene.fog = fog; r.setRenderTarget(null); r.setClearColor(cc, ca); r.autoClear = ac; r.shadowMap.autoUpdate = au; for (const [o, [v, c]] of vis) { o.visible = v; if (c !== undefined) o.count = c; } over.forEach(m => m.dispose()); 
  // third channel: the roofs blurred over ~1.5 m, for a light that fades smoothly under the eaves
  const out = new THREE.WebGLRenderTarget(N, N, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, uniforms: { t: { value: rt.texture } }, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy,0.,1.); }', fragmentShader: `varying vec2 u; uniform sampler2D t; void main(){ vec4 c = texture2D(t,u); float s = 0., w = 0., g = 0.; for(int y=-3;y<=3;y++) for(int x=-3;x<=3;x++){ float k = exp(-float(x*x+y*y)*.16); s += texture2D(t,u+vec2(x,y)*1.25/${N}.).r*k; vec2 h = texture2D(t,u+vec2(x,y)*3.1/${N}.).rg; g += clamp((h.g-c.r-1.)*.4,0.,1.)*k; w += k; } gl_FragColor = vec4(c.rg,s/w,g/w); }` })); q.frustumCulled = false; r.setRenderTarget(out); r.render(q, cam); r.setRenderTarget(null); q.material.dispose(); rt.dispose(); U.tOcc.value = out.texture; return out;
}
