// Day and night: palette by hour, sun and moon, painted clouds baked in a sky texture, dome, light and ambient colours.
import * as THREE from 'three';
import { U, NOISE } from './materials.js';
const { lerp, clamp, smoothstep, damp } = THREE.MathUtils, hex = h => new THREE.Color('#' + h), DAY = 24;
/* hour | zenith, middle, horizon, glow (near the sun) | light colour, strength | ambient from above, from below, strength | exposure */
const KEYS = [
  [0, '050d24', '0c2147', '1d3d6b', '1d3d6b', '93aef2', 1.42, '43609a', '28385f', .50, 1.18],
  [5.0, '060f28', '10264f', '274a7a', '3a4f80', '93aef2', 1.05, '44609a', '28385f', .50, 1.18],
  [6.0, '18264f', '47508c', '8f7aa8', 'd58ca0', '9aa8f0', 0, '5a6cae', '3c3f6c', .50, 1.12],
  [6.8, '2f4c8c', '8d8cc0', 'e0a3b0', 'ffb48a', 'ff9a72', 2.0, '8c96d0', '66608e', .62, 1.04],
  [8.0, '3c6bab', '86a9d4', 'c9cfe4', 'ffe0c0', 'ffcf9f', 3.0, '8fb0e0', '8493b4', .72, 1.0],
  [10.0, '3f74b4', '86b0da', 'c6daec', 'eaf0f4', 'fff0de', 3.3, '9dbbe2', '99a9c0', .78, .98],
  [14.0, '3f74b4', '86b0da', 'c6daec', 'eaf0f4', 'fff0de', 3.3, '9dbbe2', '99a9c0', .78, .98],
  [15.6, '3d68a6', '88a6d2', 'cfcbe0', 'ffdcb4', 'ffd29c', 3.2, '8fabdc', '8590b2', .74, 1.0],
  [16.6, '33579a', '7f94c8', 'e0b2b8', 'ffb27e', 'ffac70', 3.0, '8a98d4', '6f6a98', .66, 1.03],
  [17.4, '254280', '6472ae', 'e0949c', 'ff9566', 'ff8c5e', 1.7, '748ac2', '565a88', .58, 1.08],
  [18.0, '182c62', '40508e', '9c7098', 'e07a80', 'c08ad0', 0, '5c6cb4', '3c4274', .50, 1.12],
  [18.9, '0b1a40', '1d3468', '3f5a8e', '6a6496', '93aef2', .35, '4c659f', '22366a', .54, 1.16],
  [19.8, '060f28', '0e2550', '214474', '214474', '93aef2', 1.35, '44609a', '28385f', .50, 1.18],
].map(([h, ...k]) => ({ h, zen: hex(k[0]), mid: hex(k[1]), hor: hex(k[2]), glow: hex(k[3]), sun: hex(k[4]), si: k[5], up: hex(k[6]), dn: hex(k[7]), amb: k[8], exp: k[9] }));
export const RISE = 6.4, SET = 17.8;

const PAINT = /* glsl */`
varying vec2 vUv; uniform vec3 uZen, uMid, uHor, uGlow, uSunC, uSunD, uMoonD, uGrey; uniform float uCloud, uT, uHaze, uDusk; ${NOISE}
float fbm(vec2 p){ float a = .5, s = 0.; for(int i=0;i<6;i++){ s += a*vnoise(p); p = mat2(1.62,1.18,-1.18,1.62)*p+3.1; a *= .5; } return s; }
void main(){ vec2 p = (vUv-.5)/.45; float r2 = dot(p,p); vec3 d = vec3(2.*p.x, 1.-r2, 2.*p.y)/(1.+r2); float y = max(d.y,0.);
  float mu = dot(d,uSunD), side = max(0., .5+.5*dot(normalize(d.xz+1e-4), normalize(uSunD.xz))); vec3 c = mix(uHor, uMid, smoothstep(.0,.30,y)); c = mix(c, uZen, smoothstep(.16,.85,y));
  c = mix(c, uGlow, pow(side,2.5)*exp(-y*5.5)*(.35+.5*uDusk)); c += uGlow*pow(max(mu,0.),8.)*.22*(1.-uCloud*.7); vec3 grey = uGrey*(.88+.22*smoothstep(.0,.8,y)); c = mix(c, grey, uCloud*.80);
  // two sheets of cloud on a dome: soft high veils and a painterly lower bank, lit on the side of the sun
  vec2 q = d.xz/(y+.16); vec2 dr = vec2(uT*.006, uT*.0025), sd = normalize(uSunD.xz+1e-4); float fade = smoothstep(.0,.10,d.y);
  float hi = fbm(vec2(q.x*.55+q.y*.2, q.y*1.6)+dr*1.6+fbm(q*.8)*.7); hi = smoothstep(.50-.12*uCloud,.86,hi)*.55; c = mix(c, mix(uHor*1.12, uSunC, .25), hi*fade*(1.-uCloud*.5)*.75);
  vec2 w = q*.55+dr; float wa = fbm(w*1.3+4.); w += (wa-.5)*.95; float n = fbm(w), cov = mix(.585,.30,uCloud), fr = fbm(w*4.3+9.); n -= (1.-smoothstep(cov,cov+.30,n))*(fr-.42)*.26; float a = smoothstep(cov, cov+.115, n);
  float n2 = fbm(w+sd*.10), n3 = fbm(w+sd*.26), lit = clamp(.55+(n-n2)*3.4+(n-n3)*1.7,0.,1.), thick = smoothstep(cov+.04,cov+.40,n);
  vec3 shade = mix(uMid*.80, grey*.86, uCloud), light = mix(mix(uHor*1.18, uSunC*.95, .45), grey*1.16, uCloud*.85); vec3 cl = mix(light, shade, clamp(thick*.75+(1.-lit)*.55,0.,1.)); cl *= .93+.16*fr; cl += uGlow*(pow(max(mu,0.),5.)*(1.-thick)*.45+pow(max(mu,0.),14.)*smoothstep(.55,.05,abs(a-.45))*.5)*(1.-uCloud*.6); c = mix(c, cl, a*fade*(.86-.2*uCloud));
  c = mix(c, mix(uHor, grey, uCloud*.85), exp(-y*(9.-6.*uHaze))*(.35+.6*uHaze)); gl_FragColor = vec4(c, max(a*(.75+.25*thick), hi*.35)*fade); }`;
const DOME_V = 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position = p.xyww; }';
const DOME_F = /* glsl */`
varying vec3 vD; uniform sampler2D tSky; uniform vec3 uSunD, uMoonD, uSunC, uHor; uniform float uStar, uTime, uCloud, uSunA, uMoonA; ${NOISE}
void main(){ vec3 d = normalize(vD); vec3 e = d; e.y = max(e.y,-.04); vec4 s = texture2D(tSky, e.xz/(1.+e.y)*.45+.5); vec3 c = s.rgb; float clr = 1.-s.a, up = smoothstep(.02,.25,d.y);
  if (uStar > .01) { vec3 a = abs(d); vec2 f = a.y > .5 ? d.xz/a.y*.5 : a.x > a.z ? vec2(d.z/a.x, d.y)*.9+4. : vec2(d.x/a.z, d.y)*.9+9.; float st = 0.; for(int l=0;l<2;l++){ vec2 g = f*(l==0 ? 58. : 128.); vec2 i = floor(g); float h = h21(i+float(l)*31.); if (h > .80) { vec2 o = vec2(h21(i+5.1),h21(i+9.7))*.7+.15; float m = fract(h*57.); float r = length(fract(g)-o); st += smoothstep(.052+.055*m,.0,r)*(.20+2.*m*m*m*m)*(.8+.2*sin(uTime*(1.+m*2.)+h*60.))*(l==0 ? 1. : .55); } } vec3 mw = normalize(vec3(.55,.42,-.72)); float bd = dot(d,mw); bd = exp(-bd*bd*26.)*(.35+.9*vnoise(f*9.)*vnoise(f*23.+3.)*1.6); c += (vec3(.75,.86,1.1)*st*(1.+bd)+vec3(.030,.040,.075)*bd)*uStar*up*clr*clr*1.15; }
  float mu = dot(d,uSunD); c += uSunC*uSunA*(smoothstep(.99955,.99972,mu)*7.*clr*clr + pow(max(mu,0.),900.)*1.3*(.25+.75*clr) + pow(max(mu,0.),70.)*.16);
  float mm = dot(d,uMoonD); if (uMoonA > .01) { vec3 X = normalize(cross(vec3(0.,1.,0.),uMoonD)), Y = cross(uMoonD,X); vec2 q = vec2(dot(d,X),dot(d,Y))/.026; float r = length(q), disc = smoothstep(1.,.94,r)*step(0.,mm); float mare = vnoise(q*2.1+4.)*.6+vnoise(q*4.7)*.4; vec3 mc = vec3(1.05,1.10,1.18)*(1.02-.42*smoothstep(.42,.68,mare))*(.78+.22*sqrt(max(0.,1.-r*r))); c = mix(c, mc*1.5, disc*uMoonA*(.25+.75*clr)); c += vec3(.38,.52,.85)*(pow(max(mm,0.),350.)*.34+pow(max(mm,0.),24.)*.075)*uMoonA*(.35+.65*clr); float an = acos(clamp(mm,-1.,1.)), ring = exp(-pow((an-.150)/.030,2.))*.032+exp(-pow((an-.385)/.022,2.))*.022*smoothstep(.02,.2,d.y); c += mix(vec3(.75,.80,.95), vec3(.92,.82,.76), smoothstep(.12,.20,an)*smoothstep(.34,.24,an))*ring*uMoonA*(.6+.8*s.a); }
  gl_FragColor = vec4(c,1.); }`;

export class Sky {
  constructor(G) {
    this.G = G; this.hours = 16.5; this.day = 1; this.dayLength = 24 * 60; this.night = 0; this.sunDir = new THREE.Vector3(); this.moonDir = new THREE.Vector3(); this.exposure = 1; this.cloud = 0; this.skipping = null; this.frame = 0; this.lightDir = new THREE.Vector3(0, 1, 0);
    const c = () => ({ value: new THREE.Color() }), n = (x = 0) => ({ value: x });
    this.rt = new THREE.WebGLRenderTarget(1280, 1280, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); U.tSky.value = this.rt.texture;
    const u = this.u = { uZen: c(), uMid: c(), uHor: c(), uGlow: c(), uSunC: c(), uGrey: c(), uSunD: { value: this.sunDir }, uMoonD: { value: this.moonDir }, uCloud: n(), uT: n(), uHaze: n(), uDusk: n(), tSky: U.tSky, uStar: n(), uTime: U.uTime, uSunA: n(), uMoonA: n() };
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: u, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy,0.,1.); }', fragmentShader: PAINT, depthTest: false, depthWrite: false })); this.quad.frustumCulled = false; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), new THREE.ShaderMaterial({ uniforms: u, vertexShader: DOME_V, fragmentShader: DOME_F, side: THREE.BackSide, depthWrite: false })); this.dome.frustumCulled = false; this.dome.renderOrder = 900; this.dome.matrixAutoUpdate = false; G.scene.add(this.dome);
    this.sun = new THREE.DirectionalLight(0xffffff, 1); this.sun.castShadow = true; this.hemi = new THREE.HemisphereLight(0xffffff, 0xffffff, 1); G.scene.add(this.sun, this.sun.target, this.hemi); G.scene.fog = new THREE.FogExp2(0x9fb6cc, .004);
    const sh = this.sun.shadow; sh.camera.near = 1; sh.camera.far = 420; sh.bias = -.00025; sh.normalBias = .15; sh.radius = 1.25; sh.camera.layers.enable(1); this.half = 58; this.k = Object.fromEntries(['zen', 'mid', 'hor', 'glow', 'sun', 'up', 'dn'].map(k => [k, new THREE.Color()])); this.setHours(16.5);
  }
  setHours(h) { this.hours = ((h % DAY) + DAY) % DAY; this.skipping = null; this.last = Math.floor(this.hours); this.place(true); this.frame = 0; }
  /** lets `hours` go by in `seconds` (sleeping, meditating) */
  skip(hours, seconds = 4) { this.skipping = { left: hours, rate: hours / Math.max(.01, seconds) }; }
  place(force) {
    const h = this.hours, a = Math.PI * (h - RISE) / (SET - RISE); this.sunDir.set(Math.cos(a), Math.sin(a) * .57 - .012, .16 + .62 * Math.max(0, Math.sin(a))).normalize(); if (h < RISE || h > SET) this.sunDir.y = -Math.abs(this.sunDir.y);
    const m = Math.PI * (((h - 17.2 + DAY) % DAY) / 13.6); this.moonDir.set(Math.cos(m) * .95, Math.sin(m) * .60 - .02, -.46).normalize(); if (m > Math.PI) this.moonDir.y = -Math.abs(this.moonDir.y) - .05;
    this.night = 1 - smoothstep(h, 5.6, 7.0) * (1 - smoothstep(h, 17.3, 18.9)); let i = KEYS.length - 1; while (i > 0 && KEYS[i].h > h) i--; const A = KEYS[i], B = KEYS[(i + 1) % KEYS.length], t = clamp((h - A.h) / ((B.h > A.h ? B.h : B.h + DAY) - A.h), 0, 1);
    for (const n in this.k) this.k[n].lerpColors(A[n], B[n], t); this.si = lerp(A.si, B.si, t); this.amb = lerp(A.amb, B.amb, t); this.exp = lerp(A.exp, B.exp, t);
    const isDay = h > 6.0 && h < 18.0, src = isDay ? this.sunDir : this.moonDir; const want = src.clone(); want.y = Math.max(want.y, .13); want.normalize(); if (force || isDay !== this.isDay || want.angleTo(this.lightDir) > .0022) this.lightDir.copy(want); this.isDay = isDay;
    this.duskK = Math.max(1 - Math.abs(h - 17.3) / 1.5, 1 - Math.abs(h - 6.6) / 1.3, 0);
  }
  update(dt, w) {
    const G = this.G; let adv = G.state === 'play' ? dt / this.dayLength * DAY : 0; if (this.skipping) { const s = Math.min(this.skipping.left, this.skipping.rate * dt); adv += s; this.skipping.left -= s; if (this.skipping.left <= 1e-6) this.skipping = null; }
    const h0 = this.hours; this.hours += adv; if (this.hours >= DAY) { this.hours -= DAY; this.day++; } const hr = Math.floor(this.hours); if (hr !== this.last) { this.last = hr; G.events.emit('hour', { h: hr }); } if (h0 < RISE && this.hours >= RISE && adv < 12) G.events.emit('dawn', {}); if (h0 < SET && this.hours >= SET) G.events.emit('dusk', {});
    this.place(false); this.apply(w);
  }
  /** w: current weather values { cloud, fog, haze, sun, flash } */
  apply(w) {
    const { k, u } = this, lum = c => c.r * .3 + c.g * .59 + c.b * .11, cl = w.cloud; u.uZen.value.copy(k.zen); u.uMid.value.copy(k.mid); u.uHor.value.copy(k.hor); u.uGlow.value.copy(k.glow); u.uSunC.value.copy(k.sun);
    const L = lum(k.hor) * .55 + lum(k.mid) * .45, day = 1 - this.night; u.uGrey.value.setRGB(L * lerp(.62, .84, day), L * lerp(.95, .98, day), L * lerp(1.75, 1.20, day)); u.uGrey.value.lerp(k.hor, .22 + .30 * this.duskK);
    u.uCloud.value = cl; u.uHaze.value = w.haze; u.uDusk.value = this.duskK; u.uT.value += .016 * (1 + w.wind * 2); u.uStar.value = smoothstep(this.night, .55, 1) * Math.pow(1 - cl, 1.3); u.uSunA.value = this.isDay ? clamp(this.si, 0, 1) * (1 - cl * .82) : 0; u.uMoonA.value = smoothstep(this.moonDir.y, -.02, .06) * lerp(.25, 1, smoothstep(this.night, .1, .9)) * (1 - cl * .75);
    // light
    const s = this.sun, I = this.si * lerp(1, this.isDay ? .20 : .42, w.sun); s.color.copy(k.sun).lerp(u.uGrey.value, cl * .45); s.intensity = I; U.uSunCol.value.copy(s.color).multiplyScalar(I); U.uSunDir.value.copy(this.lightDir);
    const am = this.amb * lerp(1, 1.10, cl); U.uSky.value.copy(k.up).lerp(u.uGrey.value, cl * .45).multiplyScalar(am); U.uGnd.value.copy(k.dn).lerp(u.uGrey.value, cl * .35).multiplyScalar(am * .85).add(B1.copy(U.uSunCol.value).multiplyScalar(.045 * (.5 + U.uSnow.value) * Math.max(.2, this.lightDir.y))); this.hemi.color.copy(U.uSky.value).multiplyScalar(3.14); this.hemi.groundColor.copy(U.uGnd.value).multiplyScalar(3.14); this.hemi.intensity = 1;
    // fog: same family of colours as the horizon, so the far world melts into the sky
    const F = U.uFogCol.value.copy(k.hor).lerp(k.mid, .38).lerp(u.uGrey.value, Math.min(1, cl * .85)).multiplyScalar(.96); U.uFogHi.value.copy(k.mid).lerp(k.zen, .25).lerp(u.uGrey.value, cl * .85); U.uFogSun.value.copy(k.glow).multiplyScalar((this.isDay ? .42 : .0) * (1 - cl * .75) * (.4 + .6 * this.duskK)); if (!this.isDay) U.uFogSun.value.setRGB(.05, .08, .15).multiplyScalar(1 - cl * .7);
    const nf = lerp(1, .85, this.night); U.uFogP.value.set(w.fog * nf, w.fog * .16 * nf, lerp(17, 34, w.haze), .985); this.G.scene.fog.color.copy(F); this.G.scene.fog.density = Math.sqrt(w.fog) * .055; U.uNight.value = this.night; this.exposure = this.exp;
  }
  /** shadow box that follows the player, snapped to whole texels so that the shadows never swim */
  follow(p) {
    const s = this.sun, h = this.half, sh = s.shadow, c = sh.camera, d = this.lightDir, T = 2 * h / sh.mapSize.x; if (c.right !== h) { c.left = c.bottom = -h; c.right = c.top = h; c.updateProjectionMatrix(); }
    const z = d, x = X.set(0, 1, 0).cross(z).normalize(), y = Y.copy(z).cross(x), a = Math.round(p.dot(x) / T) * T, b = Math.round(p.dot(y) / T) * T, e = p.dot(z); this.center ??= new THREE.Vector3(); this.center.set(0, 0, 0).addScaledVector(x, a).addScaledVector(y, b).addScaledVector(z, Math.round(e / 2) * 2); s.target.position.copy(this.center); s.position.copy(this.center).addScaledVector(z, 210); s.updateMatrixWorld(); s.target.updateMatrixWorld();
  }
  /** the clouds are repainted in eight strips, one per frame (all at once after a jump in time or weather) */
  paint(r) { const t = r.getRenderTarget(), i = this.frame++ % 8, all = this.frame === 1, N = this.rt.width, ac = r.autoClear; r.autoClear = false; this.rt.scissorTest = !all; if (!all) this.rt.scissor.set(0, N / 8 * i, N, N / 8); this.rt.texture.generateMipmaps = all || i === 7; r.setRenderTarget(this.rt); r.render(this.quad, this.cam); r.setRenderTarget(t); r.autoClear = ac; }
}
const X = new THREE.Vector3(), Y = new THREE.Vector3(), B1 = new THREE.Color();
// Shadows sharp near what casts them and softer far from it: four taps ask whether something more than 2 m away blocks the light, and only there a wide disc replaces the small filter of materials.js.
{ const k = 'shadowmap_pars_fragment', src = THREE.ShaderChunk[k], mark = 'shadow /= 144.;'; if (src.includes(mark)) THREE.ShaderChunk[k] = src.replace(mark, () => `${mark}
    { float zf = shadowCoord.z-.0050, fr = 0.; vec2 w = ts*4.5; fr = texture(shadowMap, vec3(shadowCoord.xy+vec2(w.x,w.y*.4),zf))+texture(shadowMap, vec3(shadowCoord.xy+vec2(-w.x*.4,w.y),zf))+texture(shadowMap, vec3(shadowCoord.xy+vec2(-w.x,-w.y*.4),zf))+texture(shadowMap, vec3(shadowCoord.xy+vec2(w.x*.4,-w.y),zf)); fr = 1.-fr*.25;
      if (fr > .02 && fr < .98) { float sf = 0.; for (int i = 0; i < 14; i++) { float a = float(i)*2.39996, d = sqrt((float(i)+.5)/14.); sf += texture(shadowMap, vec3(shadowCoord.xy+vec2(cos(a),sin(a))*d*ts*5.5, shadowCoord.z)); } shadow = mix(shadow, sf/14., smoothstep(.02,.30,fr)); } }`); else console.warn('[sky] soft shadow hook not found'); }
