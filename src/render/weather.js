// Weather: natural spells with smooth changes, falling snow sheltered by the real roofs, snow that settles and melts.
import * as THREE from 'three';
import { U, AREA, NOISE, ATMO, LAMPS } from './materials.js';
const { damp, clamp } = THREE.MathUtils;
//            cloud, fog density, haze, sun dimming, falling snow, wind
export const MOODS = {
  clear: { cloud: .12, fog: .0019, haze: .12, sun: 0, snow: 0, wind: .22 }, cloudy: { cloud: .72, fog: .0022, haze: .30, sun: .55, snow: 0, wind: .35 }, mist: { cloud: .55, fog: .0105, haze: .85, sun: .55, snow: 0, wind: .10 },
  rain: { cloud: .93, fog: .0060, haze: .70, sun: .84, snow: 0, rain: .85, wind: .42 }, snow: { cloud: .86, fog: .0052, haze: .62, sun: .72, snow: .62, wind: .30 }, blizzard: { cloud: 1, fog: .021, haze: 1, sun: .95, snow: 1, wind: 1 } };
/* [next mood, weight] and length of a spell in seconds. Snow or blizzard ~ 37 % of the time (see tools/render-weather.mjs) */
export const NEXT = { clear: [['cloudy', .60], ['mist', .14], ['snow', .12], ['rain', .14]], cloudy: [['clear', .48], ['snow', .30], ['rain', .16], ['mist', .06]], mist: [['clear', .68], ['snow', .12], ['rain', .20]], rain: [['clear', .45], ['mist', .35], ['cloudy', .20]], snow: [['clear', .56], ['cloudy', .28], ['blizzard', .08], ['mist', .08]], blizzard: [['snow', .6], ['cloudy', .4]] };
export const SPELL = { clear: [260, 480], cloudy: [60, 120], mist: [80, 150], rain: [110, 200], snow: [120, 260], blizzard: [70, 120] };
/** rain only falls around dawn and in the evening; asked for at another hour, it stays a grey sky */
export const rainHour = h => (h > 4.2 && h < 8.6) || (h > 15.8 && h < 21.5);
export const pick = (from, r = Math.random, h = 0) => { let k = r(); for (const [n, w] of NEXT[from]) if ((k -= w) <= 0) return n === 'rain' && !rainHour(h) ? (from === 'cloudy' ? 'clear' : 'cloudy') : n; return NEXT[from][0][0]; };
export const spell = (n, r = Math.random) => SPELL[n][0] + (SPELL[n][1] - SPELL[n][0]) * r();

export class Weather {
  constructor(G, overlay) {
    this.G = G; this.name = 'clear'; this.v = { ...MOODS.clear, rain: 0 }; this.auto = true; this.timer = 100; this.t = 0; this.fall = 0; this.drift = new THREE.Vector2(); this.sheltered = 0;
    const u = this.u = { uTime: U.uTime, uC: { value: new THREE.Vector3() }, uFall: { value: 0 }, uDrift: { value: this.drift }, uK: { value: 0 }, uWindK: { value: 0 }, tOcc: U.tOcc, tDepth: { value: null }, uNF: { value: new THREE.Vector2() }, uRes: { value: new THREE.Vector2(1, 1) }, tLA: U.tLA, tLB: U.tLB, uAreaC: U.uAreaC, uLampK: U.uLampK, uFlick: U.uFlick, uFogCol: U.uFogCol, uFogHi: U.uFogHi, uFogSun: U.uFogSun, uFogP: U.uFogP, uSunDir: U.uSunDir, uSky: U.uSky, uSunCol: U.uSunCol, uPx: { value: 1 / 800 } };
    const flakes = (n, box, size, vel, near, far, alpha) => { const g = new THREE.InstancedBufferGeometry(), pl = new THREE.PlaneGeometry(2, 2); g.index = pl.index; g.setAttribute('position', pl.attributes.position); const a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random(); g.setAttribute('s', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = 0;
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, defines: { BOX: `vec3(${box.map(v => v.toFixed(1))})`, SIZE: size.toFixed(4), VEL: vel.toFixed(2), NEAR: near.toFixed(2), FAR: far.toFixed(1), ALPHA: alpha.toFixed(2) },
        vertexShader: /* glsl */`${NOISE}${ATMO}${LAMPS} attribute vec4 s; uniform float uTime, uFall, uWindK, uPx, uK; uniform vec3 uC, uSky, uSunCol; uniform vec2 uDrift; uniform sampler2D tOcc; varying vec2 q; varying float vA, vZ, vB; varying vec3 c;
          void main(){ vec3 B = BOX; float sp = .7+s.w*.6; vec3 w = s.xyz*B; w.y -= uFall*sp*VEL; w.xz += uDrift*(.75+.5*s.w) + vec2(sin(uTime*.9+s.x*40.)+.5*sin(uTime*2.1+s.y*60.), cos(uTime*.7+s.z*50.))*(.22+.28*s.w); w = mod(w-uC+B*.5,B)+uC-B*.5;
            vec2 o = texture2D(tOcc, (w.xz-uAreaC)/${AREA}.+.5).rg; vec3 V = w-cameraPosition; float d = length(V), open = smoothstep(o.r+.05,o.r+.5,w.y); if (w.y < o.g-.5 && w.y > o.g-14.) open *= step(.45,s.x);
            vB = smoothstep(2.6,.7,d); float S = SIZE*(.55+s.w*s.w*.9); S = max(S, d*uPx*1.05)*(1.+vB*1.1); vA = open*smoothstep(.35,.9,d)*smoothstep(FAR,FAR*.55,d)*smoothstep(NEAR*.6,NEAR,d)*mix(1.,.30,vB)*ALPHA*min(1., SIZE*(.55+s.w*s.w*.9)/(d*uPx*.75));
            vec4 mv = viewMatrix*vec4(w,1.); vZ = -mv.z; vec3 L; float nr; vec3 lp = lampAt(w, 0., L, nr); c = uSky*1.9 + uSunCol*.20*(.6+.8*pow(max(dot(normalize(V),uSunDir),0.),4.)) + lp*.10; vec4 fg = fogAt(w); c = mix(c, fg.rgb*1.15, fg.a*.7);
            mv.xy += position.xy*S*vec2(1.,1.+uWindK*.25); q = position.xy; gl_Position = vA > .004 ? projectionMatrix*mv : vec4(2.,2.,2.,1.); }`,
        fragmentShader: /* glsl */`uniform sampler2D tDepth; uniform vec2 uNF, uRes; varying vec2 q; varying float vA, vZ, vB; varying vec3 c; void main(){ float r = length(q); if (r > 1.) discard; float d = texture2D(tDepth, gl_FragCoord.xy/uRes).r*2.-1., z = 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); gl_FragColor = vec4(c, mix(smoothstep(1.,.30,r), smoothstep(1.,.0,r), vB)*vA*clamp((z-vZ)*5.,0.,1.)); }` })); m.frustumCulled = false; m.visible = false; m.userData.max = n; overlay.add(m); return m; };
    this.near = flakes(13000, [24, 16, 24], .021, 1, .3, 13, 1); this.far = flakes(20000, [80, 30, 80], .055, 1.15, 8, 40, 1);
  }
  /** changes the weather by hand; it then lasts one normal spell */
  force(name, instant = false) { if (!MOODS[name]) return; this.go(name); if (instant) { Object.assign(this.v, { rain: 0 }, MOODS[name]); this.stamp = (this.stamp ?? 0) + 1; U.uSnow.value = this.settled(name); this.fall = this.t = 40; } }
  settled(n) { return { clear: .42, cloudy: .5, mist: .5, rain: .26, snow: .8, blizzard: 1 }[n]; }
  go(n) { const old = this.name; this.name = n; this.timer = spell(n); if (old !== n) this.G.events.emit('weather', { name: n }); }
  get snow() { return clamp(this.v.snow, 0, 1); } get wind() { return clamp(this.v.wind, 0, 1); }
  update(dt, cam, sheltered) {
    this.t += dt; if (this.G.state === 'play') { this.timer -= dt; if (this.timer <= 0) this.go(pick(this.name, Math.random, this.G.sky?.hours ?? 12)); } const g = MOODS[this.name], v = this.v; for (const k of ['cloud', 'haze', 'sun', 'wind']) v[k] = damp(v[k], g[k], .11, dt); v.fog = damp(v.fog, g.fog, .10, dt);
    const ready = g.snow ? clamp((v.cloud - .55) * 5, 0, 1) : 1; v.snow = Math.abs(v.snow - g.snow * ready) < .002 ? g.snow * ready : damp(v.snow, g.snow * ready, g.snow ? .12 : .2, dt);
    const wr = (g.rain ?? 0) * clamp((v.cloud - .5) * 4, 0, 1); v.rain = Math.abs(v.rain - wr) < .003 ? wr : damp(v.rain, wr, .13, dt);
    U.uSnowing.value = v.snow; const s = U.uSnow.value, to = v.snow > .15 ? 1 : v.rain > .1 ? .20 : .36; U.uSnow.value = to > s ? Math.min(to, s + dt * v.snow / 130) : Math.max(to, s - dt / (v.rain > .1 ? 140 : 420)); U.uWet.value = damp(U.uWet.value, v.rain > .05 ? 1 : v.snow > .1 ? .85 : .55, .02, dt); this.sheltered = damp(this.sheltered, sheltered ? 1 : 0, 2, dt);
    U.uBody.value = clamp(U.uBody.value + dt * (v.snow > .1 && !sheltered ? v.snow / 70 : sheltered ? -1 / 14 : -1 / 60), 0, .62);
    const gust = v.wind * (.75 + .35 * Math.sin(this.t * .37) + .25 * Math.sin(this.t * .91 + 2)); U.uWind.value = .25 + gust * 1.9; const sp = .25 + gust * 6.5, wd = U.uWindDir.value; this.drift.x = (this.drift.x + wd.x * sp * dt) % 8400; this.drift.y = (this.drift.y + wd.y * sp * dt) % 8400; this.fall += dt * (1.05 + v.wind * 1.6);
    const u = this.u, q = this.G.quality.snow ?? 1; u.uC.value.copy(cam.position); u.uFall.value = this.fall; u.uK.value = v.snow; u.uWindK.value = v.wind; u.uNF.value.set(cam.near, cam.far); for (const m of [this.near, this.far]) { m.visible = v.snow > .015; m.geometry.instanceCount = Math.floor(m.userData.max * Math.min(1, v.snow * 1.05) * q); }
  }
}
