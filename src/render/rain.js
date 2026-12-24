// Rain, everything that falls from it and everything it wets: streaks at three depths, splash crowns on ground, roofs, hat and shoulders, drips along the eaves, drops thrown by feet,
// the wetness of the world (uRain, uRainWet, uPud, uBodyWet) and the field of gusts shared by leaves, grass, cloth and sound.
// This file imports nothing of the game, so that materials.js, water.js and leaves.js may import RIPPLES, GUST and gustAt from it without a circle: render.js hands the shared shader parts over.
//   const rain = new Rain(G, post.overlay, mats)   mats = import * as mats from './materials.js' ; post.render([weather.u, lights.hu, rain.u]) ; rain.update(dt, camera) after weather.update
// Reads G.weather.v.rain (0..1). Emits: rainStart {k}, rainStop, rainOn {surface: 'open'|'water'|'tile'|'thatch'|'wood'|'cloth', room, k} (what the rain beats over the head of the hero), drip {pos}, gust {pos, k}
import * as THREE from 'three';
const { clamp, damp } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), R = (a = 0, b = 1) => a + Math.random() * (b - a), UPV = V(0, 1, 0);

/** 0..1: gusts that cross the valley along the wind at about 8 m/s. gustAt() below is the same field on the processor: what bends the grass here also lifts the leaves there */
export const GUST = /* glsl */`
float gustAt(vec2 p, vec2 D, float t){ float a = dot(p,D)*.060-t*.50, b = (p.x*D.y-p.y*D.x)*.041, g = .5+.5*sin(a+1.7*sin(b+t*.07)+.9*sin(a*.37+b*.5+2.1)); return g*g*(3.-2.*g)*(.62+.38*sin(a*.29+b*.6+t*.031)); }
`;
export function gustAt(x, z, t, D) { const a = (x * D.x + z * D.y) * .060 - t * .50, b = (x * D.y - z * D.x) * .041, g = .5 + .5 * Math.sin(a + 1.7 * Math.sin(b + t * .07) + .9 * Math.sin(a * .37 + b * .5 + 2.1)); return g * g * (3 - 2 * g) * (.62 + .38 * Math.sin(a * .29 + b * .6 + t * .031)); }

/** rings of the drops on still water: slope (d height / dx, dz) at the point q (metres). k: rain 0..1. Three sheets of cells, one ring per cell, so nothing repeats in step.
 *  Full, clearly readable rings: the version chosen by the user on 24 December. Needs h21 (NOISE) */
export const RIPPLES = /* glsl */`
vec2 rainRipples(vec2 q, float t, float k){ vec2 g = vec2(0.); for (int i = 0; i < 3; i++) { float fi = float(i), sc = 3.1+fi*1.9; vec2 p = (i == 1 ? vec2(q.y,-q.x) : q)*sc+fi*17.3, c = floor(p), f = fract(p)-.5; float r = h21(c+fi*3.7), T = t*(1.15+r*.7)+r*13., n = floor(T), a = T-n, h = h21(c+n*.137+fi*5.1); if (h > k*.92) continue;
    vec2 d = f-(vec2(h21(c+n*.311+2.3),h21(c+n*.173+8.9))-.5)*.44; float l = length(d), w = l-a*.40, e = smoothstep(.10,.0,abs(w))*(1.-a)*(1.-a)*smoothstep(.5,.40,l); vec2 s = d/max(l,.02)*sin(w*58.)*e; g += i == 1 ? vec2(-s.y,s.x) : s; } return g; }
`;

/** one second-long loops of noise shaped as rain, made at the first use: rain in the open, on tiles or straw overhead. Returns { rain, roof } of { data: Float32Array[2], rate, seconds } */
export function rainSound(rate = 32000, seconds = 7) {
  const N = Math.round(rate * seconds), fade = Math.round(rate * .5), make = f => { const ch = [0, 1].map(c => { const a = new Float32Array(N + fade); f(a, c); const o = new Float32Array(N); let e = 0; for (let i = 0; i < N; i++) { const k = i < fade ? i / fade : 1; o[i] = a[i] * Math.sqrt(k) + (i < fade ? a[N + i] * Math.sqrt(1 - k) : 0); e += o[i] * o[i]; } const g = .12 / Math.sqrt(e / N); for (let i = 0; i < N; i++) o[i] = Math.max(-1, Math.min(1, o[i] * g)); return o; }); return { data: ch, rate, seconds }; };
  const hiss = (a, lo, hi, g) => { const kl = 1 - Math.exp(-6.283 * lo / rate), kh = 1 - Math.exp(-6.283 * hi / rate); let x = 0, y = 0; for (let i = 0; i < a.length; i++) { const w = Math.random() * 2 - 1; x += (w - x) * kh; y += (x - y) * kl; a[i] += (x - y) * g; } };
  /** n drops a second: short decaying notes between f0 and f1 */
  const drops = (a, n, f0, f1, ms, g) => { for (let j = 0, m = n * a.length / rate; j < m; j++) { const s = Math.random() * a.length | 0, f = f0 * (f1 / f0) ** Math.random(), d = rate * ms / 1000 * R(.5, 1.6), v = g * Math.random() ** 3, L = Math.min(a.length - s, d * 5 | 0), w = 6.283 * f / rate; for (let i = 0; i < L; i++) a[s + i] += Math.sin(i * w * (1 + .00004 * i)) * Math.exp(-i / d) * Math.min(1, i / 12) * v; } };
  return { rain: make(a => { hiss(a, 900, 6500, .55); hiss(a, 120, 700, .16); drops(a, 260, 1400, 5200, 2.2, .5); }), roof: make(a => { hiss(a, 160, 1500, .5); drops(a, 170, 220, 900, 7, .8); drops(a, 90, 900, 2400, 2.5, .35); }) };
}

const ROOF = { machiya: 'tile', storehouse: 'tile', teahouse: 'thatch', minka: 'thatch', hall: 'tile', gate: 'tile', pagoda: 'tile', pavilion: 'tile', belltower: 'tile', dojo: 'tile', wall: 'tile', castle: 'tile', tent: 'cloth', stall: 'cloth', shrine: 'thatch' };
const EAVED = /^(machiya|minka|teahouse|storehouse|hall|gate|belltower|dojo|pavilion|shrine|pagoda|castle_gate|checkpoint_gate|wall_gate|well_a|stall)/;
const HERO = 30, STEPS = 4, DROPS = 192, EAVES = 1400;

export class Rain {
  constructor(G, overlay, mats) {
    this.G = G; const U = this.U = mats.U, { AREA, NOISE, ATMO, LAMPS } = mats; for (const k of ['uRain', 'uRainWet', 'uPud', 'uBodyWet']) U[k] ??= { value: 0 }; U.uSteps ??= { value: Array.from({ length: STEPS }, () => new THREE.Vector4(0, 0, -99, 0)) };
    this.k = 0; this.fall = 0; this.drift = new THREE.Vector2(); this.vel = V(0, -8.5, 0); this.wasOn = false; this.look = 0; this.over = null; this.cover = 99; this.overKey = ''; this.gk = 0; this.drip = 0; this.dripT = 0; this.si = 0; this.on = true;
    const pick = (...n) => Object.fromEntries(n.filter(k => U[k]).map(k => [k, U[k]])), u = this.u = { ...pick('uTime', 'tOcc', 'tGround', 'uGroundN', 'tLA', 'tLB', 'uLampK', 'uFlick', 'uFogCol', 'uFogHi', 'uFogSun', 'uFogP', 'uSunDir', 'uSky', 'uSunCol', 'uSnow', 'uWater', 'uWindDir', 'uAreaC', 'uRain', 'uNight'), uC: { value: V() }, uFall: { value: 0 }, uDrift: { value: this.drift }, uVel: { value: this.vel }, uPx: { value: 1 / 800 }, uHero: { value: new THREE.Vector4(0, 0, 0, 0) }, uDrip: { value: 0 }, tDepth: { value: null }, uNF: { value: new THREE.Vector2(.1, 1000) }, uRes: { value: new THREE.Vector2(1, 1) } };
    // the shelter map may follow the camera one day (uAreaC, docs/WORLD2.md): both cases work
    const areaC = !!U.uAreaC, OCC = `${areaC && !/uAreaC/.test(LAMPS + ATMO) ? 'uniform vec2 uAreaC;' : ''} uniform sampler2D tOcc; vec4 occAt(vec2 p){ vec2 q = (p${areaC ? '-uAreaC' : ''})/${AREA.toFixed(1)}+.5; return any(lessThan(q,vec2(.002)))||any(greaterThan(q,vec2(.998))) ? vec4(-99.) : texture2D(tOcc,q); }`;
    const HEAD = /* glsl */`${NOISE}${ATMO}${LAMPS}${GUST}${OCC} uniform float uTime, uPx, uRain, uSnow, uWater, uNight, uDrip, uFall; uniform vec3 uC, uSky, uSunCol, uVel; uniform vec4 uHero; uniform vec2 uDrift, uWindDir, uGroundN; uniform sampler2D tGround; varying vec2 q; varying float vA, vZ, vK, vR; varying vec3 c;
      /** a drop is a small lens: it shows the sky from everywhere and flares up when a lamp stands behind it */
      vec3 dropLight(vec3 w, vec3 Vn, float lamp){ vec3 L; float nr; vec3 lp = lampAt(w, 0., L, nr); float f = max(dot(Vn,L),0.); vec4 fg = fogAt(w); vec3 l = uSky*(1.7+.9*uNight) + uSunCol*(.10+.55*pow(max(dot(Vn,uSunDir),0.),6.)) + lp*(.07+.34*f*f*f)*lamp; return mix(l, fg.rgb*1.2, fg.a*.75); }
      /** 0 for a drop between the lens and the hero: a line across his back reads as a scratch on the picture. uHero: his chest, 1 when he is there */
      float clearOf(vec3 w){ if (uHero.w < .5) return 1.; vec3 h = uHero.xyz-cameraPosition, d = w-cameraPosition; float t = dot(d,h)/dot(h,h); if (t > 1. || t < .02) return 1.; vec3 o = d/t-h; return max(smoothstep(.50,.85,length(o.xz)), smoothstep(1.15,1.5,abs(o.y))); }
      void gone(){ gl_Position = vec4(2.,2.,2.,1.); }
      void put(vec3 w, vec3 side, vec3 up, vec2 half2){ vec4 mv = viewMatrix*vec4(w+side*position.x*half2.x+up*position.y*half2.y, 1.); vZ = -mv.z; q = position.xy; gl_Position = projectionMatrix*mv; }`;
    const FHEAD = `uniform sampler2D tDepth; uniform vec2 uNF, uRes; varying vec2 q; varying float vA, vZ, vK, vR; varying vec3 c; float gap(){ float d = texture2D(tDepth, gl_FragCoord.xy/uRes).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x))-vZ; }\n`;
    // splash of a drop: a breath of spray on the ground and five droplets flying apart, each with its own reach and height. vK: age 0..1, vR: random, q.y from -1 (ground) to 1
    const CROWN = /* glsl */`float crown(vec2 p, float a, float r){ p.y = p.y*.5+.5; float o = 1.-a, s = smoothstep(.55,.0,length(vec2(p.x/(.35+.9*a),(p.y-.07)*4.5)))*o*o*.42; for (int i = 0; i < 5; i++) { float h1 = fract(r*17.3+float(i)*.618), h2 = fract(r*31.7+float(i)*.371), k = (h1-.5)*2.; vec2 v = vec2(k*(.35+.60*h2), (.30+.62*h2)*(1.-.35*abs(k))), d = p-vec2(v.x*sqrt(a), 4.*a*o*v.y+.05); vec2 dir = normalize(vec2(v.x*.6,(1.-2.*a)*v.y*2.+.01)); d = vec2(dot(d,vec2(-dir.y,dir.x)), dot(d,dir)*.55); s = max(s, smoothstep(.034+.036*h1,.008,length(d))*(.55+.45*h2)*smoothstep(1.,.7,a)); } return s; }\n`;
    const quad = new THREE.PlaneGeometry(2, 2), inst = (n, attrs) => { const g = new THREE.InstancedBufferGeometry(); g.index = quad.index; g.setAttribute('position', quad.attributes.position); for (const [k, a] of Object.entries(attrs)) g.setAttribute(k, a); g.instanceCount = n; return g; }, seeds = n => { const a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random(); return new THREE.InstancedBufferAttribute(a, 4); }, dyn = n => new THREE.InstancedBufferAttribute(new Float32Array(n * 4).fill(-99), 4).setUsage(THREE.DynamicDrawUsage);
    const add = (name, g, vertexShader, fragmentShader, defines = {}) => { const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, defines, vertexShader: HEAD + vertexShader, fragmentShader: FHEAD + fragmentShader })); m.name = 'rain_' + name; m.frustumCulled = false; m.visible = false; m.userData.max = g.instanceCount; overlay.add(m); return m; };

    // ---- streaks: a box of drops around the lens, one box per depth
    const streaks = (name, n, box, len, wid, near, far, alpha) => add(name, inst(n, { s: seeds(n) }), /* glsl */`attribute vec4 s; void main(){ vec3 B = BOX; float sp = .86+.28*s.w; vec3 w = s.xyz*B; w.y -= uFall*sp; w.xz += uDrift*sp; w = mod(w-uC+B*.5,B)+uC-B*.5; vec3 Vv = w-cameraPosition; float d = length(Vv); vec3 Vn = Vv/d; vA = 0.;
        if (d > FAR || d < NEAR || dot(Vn, vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])) > -.2) { gone(); return; }
        vec3 A = normalize(uVel*vec3(1./sp,1.,1./sp)); vec2 up = A.xz/A.y; float H = min(2.2, .7/max(length(up),1e-3)); vec4 o = occAt(w.xz+up*H); float open = step(o.r+.02, w.y+H); open *= step(occAt(w.xz).r-14., w.y);      // rain comes in slanting under the edge of a roof, never through a wall
        if (w.y < o.g-.5 && w.y > o.g-14.) open *= step(.5,s.x); if (open < .5 || w.y < uWater) { gone(); return; }
        float g = gustAt(w.xz, uWindDir, uTime), wide = d*uPx*1.15, W = WID*(.7+.6*s.y), sh = max(W, wide); vec3 side = normalize(cross(A,Vn)); vA = ALPHA*uRain*(.55+.75*g)*min(1., W/wide*1.5)*smoothstep(NEAR,NEAR*2.2,d)*smoothstep(FAR,FAR*.55,d)*clearOf(w); if (vA < .004) { gone(); return; }
        c = dropLight(w, Vn, 1.); vK = 0.; vR = s.w; put(w, side, -A, vec2(sh, LEN*(.7+.6*s.w)*.5)); }`,
      'void main(){ float x = 1.-abs(q.x), y = q.y*.5+.5; float a = x*smoothstep(0.,.12,y)*(1.-y*y*.85); gl_FragColor = vec4(c, a*vA*clamp(gap()*5.,0.,1.)); }', { BOX: `vec3(${box.map(v => v.toFixed(1))})`, LEN: len.toFixed(3), WID: wid.toFixed(5), NEAR: near.toFixed(2), FAR: far.toFixed(1), ALPHA: alpha.toFixed(2) });
    this.streaks = [streaks('near', 1500, [11, 9, 11], .15, .0011, 1.3, 6, .30), streaks('mid', 9000, [30, 15, 30], .52, .0032, 3.5, 16, .62), streaks('far', 10000, [76, 30, 76], 1.1, .0085, 10, 40, .55)];

    // ---- crowns on whatever the shelter map shows from above: ground, water, roofs. Every place is used once, then drawn anew
    const CROWN_V = /* glsl */`void crownPut(vec3 w, float S, float a, float r, float k){ vec3 Vv = w-cameraPosition; float d = length(Vv); vec3 Vn = Vv/d, side = normalize(vec3(-Vn.z,0.,Vn.x)); float wide = d*uPx*1.3, sh = max(S,wide); vA = k*min(1.,S*S/(wide*wide)*1.6); if (vA < .01) { gone(); return; } vK = a; vR = r; c = dropLight(w+vec3(0.,.25,0.), Vn, .8); put(w+vec3(0.,sh*.86,0.), side, vec3(0.,1.,0.), vec2(sh, sh*.92)); }\n`;
    const CROWN_F = `${CROWN} void main(){ float a = crown(q, vK, vR)*vA*clamp((gap()+.07)*14.,0.,1.); if (a < .004) discard; gl_FragColor = vec4(c, a); }`;
    this.crowns = add('crowns', inst(4200, { s: seeds(4200) }), /* glsl */`${CROWN_V} attribute vec4 s; vec4 land(vec2 p){ vec4 o = occAt(p); vec4 g = texture2D(tGround,(clamp(p/uGroundN.y+.5,0.,1.)*(uGroundN.x-1.)+.5)/uGroundN.x); return vec4(abs(o.r-g.r) < .45 || o.r < -90. ? g.r : o.r, o.r-g.r, g.a, o.g); }
      void main(){ float T = .30+.16*s.z, t = uTime/T+s.w*7., n = floor(t), a = t-n, big = s.w < .34 ? 9. : 32.; vec2 h = vec2(h21(s.xy*91.+n*.731), h21(s.yx*83.+n*.397)); vec2 w = h*big; w = mod(w-uC.xz+big*.5,big)+uC.xz-big*.5; vec2 dv = w-cameraPosition.xz; float d = length(dv); vA = 0.;
        if (d > big*.5 || h21(h+3.1) > uRain*1.05 || dot(dv, -vec2(viewMatrix[0][2],viewMatrix[2][2])) < -.5) { gone(); return; } vec4 l = land(w); if (l.y > .45) { float e = max(abs(occAt(w+vec2(.24,0.)).r-l.x), abs(occAt(w+vec2(0.,.24)).r-l.x)); if (e > .34) { gone(); return; } }
        // snow swallows the drop: no crown on it. Roofs, walls and everything beside the paths are white all winter; on the paths the same large noise as in materials.js tells where the snow still lies
        float y = l.x, big2 = vnoise(w*.055)*.6+vnoise(w*.17+9.)*.4, cov = .30+.28*uSnow+.55*(big2-.5), soft = l.y > .45 ? step(.05,uSnow) : max(1.-smoothstep(.55,.80,l.z), smoothstep(.34,.48,cov)*step(.05,uSnow)); float onW = 0.; if (y < uWater) { y = uWater; soft = .55; onW = 1.; } if (y < l.w-1.) soft = max(soft,.5); if (h21(h+7.7) < soft) { gone(); return; }
        crownPut(vec3(w.x,y+.006,w.y), (.014+.024*s.z*s.z)*(1.-.35*soft)*(1.-.25*onW), a, s.x, (.36-.18*onW)*smoothstep(big*.5,big*.34,d)*smoothstep(.3,1.2,d)); }`, CROWN_F);
    // ---- the same on the hat and the shoulders, places kept in the space of the bones
    this.hp = dyn(HERO); this.hero = add('hero', inst(HERO, { p: this.hp }), `${CROWN_V} attribute vec4 p; void main(){ if (p.w < 0. || p.w >= 1.) { gone(); return; } crownPut(p.xyz, .008+.007*fract(p.x*37.), p.w, fract(p.z*51.), .42); }`, CROWN_F); this.spots = Array.from({ length: HERO }, () => ({ bone: null, l: V(), t: 9, T: .25 }));

    // ---- drips: a drop swells at the edge of a roof, falls, breaks on the ground
    this.ea = dyn(EAVES); this.eb = dyn(EAVES); this.eaves = add('eaves', inst(0, { p: this.ea, s: this.eb }), /* glsl */`${CROWN_V} attribute vec4 p, s; void main(){ vA = 0.; if (s.w > uDrip) { gone(); return; } vec3 Vv = p.xyz-cameraPosition; float d = length(Vv); if (d > 24.) { gone(); return; } float H = max(p.y-s.x,.2), tf = sqrt(H/4.9), hang = mix(2.6,.22,smoothstep(.05,.9,uDrip))*(.6+.8*s.z), T = hang+tf+.34, t = uTime+p.w*T*7.3, n = floor(t/T); t -= n*T; vec3 w = p.xyz; float fd = smoothstep(24.,16.,d);
        w.xz += (vec2(h21(p.xz+n*.37),h21(p.zx+n*.61))-.5)*.05; vR = fract(p.w*9.1+n*.37); if (t > hang+tf) { if (s.y > .5) { gone(); return; } w.y = s.x+.006; crownPut(w, .034+.016*s.z, (t-hang-tf)/.34, vR, .75*fd); vK += 2.; return; }
        float f = max(t-hang,0.), v = 9.8*f; w.y -= 4.9*f*f+.012; w.xz += uWindDir*f*f*.35; vec3 Vn = normalize(w-cameraPosition), side = normalize(vec3(-Vn.z,0.,Vn.x)); float wide = d*uPx*1.25, W = .0026*(t < hang ? .3+.7*t/hang : 1.), sh = max(W,wide); vK = 0.; vA = .8*fd*smoothstep(.35,1.1,d)*min(1.,W/wide*1.4); c = dropLight(w, Vn, 1.3)*1.25; put(w, side, vec3(0.,1.,0.), vec2(sh, max(sh, .0035+v*.0075))); }`,
      `${CROWN} void main(){ float a = vK > 1.5 ? crown(q, vK-2., vR) : smoothstep(1.,.35,length(q*vec2(1.,.96))); a *= vA*clamp((gap()+.07)*14.,0.,1.); if (a < .004) discard; gl_FragColor = vec4(c, a); }`);
    this.houses = null; this.edges = new Map(); this.job = null; this.en = 0;

    // ---- drops thrown by feet, rolls and falls
    this.d0 = dyn(DROPS); this.d1 = dyn(DROPS); this.di = 0; this.lastDrop = -99; this.drops = add('drops', inst(DROPS, { p: this.d0, v: this.d1 }), /* glsl */`attribute vec4 p, v; void main(){ float t = uTime-p.w; vA = 0.; if (t < 0. || t > .8) { gone(); return; } vec3 w = p.xyz+v.xyz*t-vec3(0.,4.9*t*t,0.); if (w.y < p.y-.02) { gone(); return; } vec3 Vv = w-cameraPosition, sp = v.xyz-vec3(0.,9.8*t,0.); float d = length(Vv), l = length(sp); vec3 Vn = Vv/d, A = sp/max(l,.01), side = normalize(cross(Vn,A)+1e-5); float wide = d*uPx*1.2, sh = max(v.w,wide); vA = .8*min(1.,v.w/wide*1.3); vK = vR = 0.; c = dropLight(w,Vn,1.); put(w, side, A, vec2(sh, sh+l*.007)); }`,
      'void main(){ gl_FragColor = vec4(c, smoothstep(1.,.3,length(q))*vA*clamp((gap()+.05)*12.,0.,1.)); }');
    const wetHere = p => G.world.height(p.x, p.z) > G.world.water && U.uRainWet.value > .25 && Math.abs(p.y - G.world.height(p.x, p.z)) < .4 && G.world.sample(p.x, p.z, 1) > .35 && p.distanceToSquared(G.camera.position) < 500 && !this.roofed(p);
    G.events.on('step', e => { if (!e?.pos || !wetHere(e.pos)) return; const run = e.run ? 1 : 0; this.throw(e.pos, 10 + 24 * run, .55 + .75 * run); this.stepRing(e.pos, .6 + .4 * run); });
    for (const [n, k, m] of [['land', 40, 1.7], ['roll', 34, 1.5]]) G.events.on(n, e => { if (e?.pos && wetHere(e.pos)) { this.throw(e.pos, k, m); this.stepRing(e.pos, 1.4); } });
  }
  /** gust at a place, 0..1, and the wind there in m/s (horizontal), the one everybody should use */
  gust(p) { return gustAt(p.x, p.z, this.U.uTime.value, this.U.uWindDir.value); }
  windAt(p, out = V()) { const D = this.U.uWindDir.value, s = (.35 + this.U.uWind.value * 1.9) * (.45 + 1.1 * this.gust(p)); return out.set(D.x * s, 0, D.y * s); }
  /** does a drop from an eave land on snow? */
  snowy(x, y, z) { const W = this.G.world, g = W.height(x, z); return y > W.water + .02 && (Math.abs(y - g) > .3 || W.sample(x, z, 1) < .5); }
  roofed(p) { return !!this.G.world.col.raycast(V(p.x, p.y + 1.9, p.z), UPV, 12, { terrain: false, filter: it => it.kind !== 'door' && !/^(pine|cedar|bare|maple|persimmon|plum|bamboo)/.test(it.kind ?? '') }); }
  throw(p, n, k) { const t = this.U.uTime.value; this.lastDrop = t; for (let i = 0; i < n; i++) { const j = this.di = (this.di + 1) % DROPS, a = R(0, 6.283), s = R(.35, 1.2) * k; this.d0.setXYZW(j, p.x + Math.cos(a) * .11, p.y + .015, p.z + Math.sin(a) * .11, t + R(0, .03)); this.d1.setXYZW(j, Math.cos(a) * s, R(.6, 1.7) * (.6 + .4 * k), Math.sin(a) * s, R(.0036, .0100)); } this.d0.needsUpdate = this.d1.needsUpdate = true; }
  stepRing(p, s) { this.U.uSteps.value[this.si = (this.si + 1) % STEPS].set(p.x, p.z, this.U.uTime.value, s); }

  // ---- the edges of the roofs, found once per building by rays from above, a few each frame
  edge(o, ms) {
    const W = this.G.world, j = this.job ??= { o, i: 0, out: [], box: o.collider.shape.g.boundingBox, f: it => it === o.collider }, b = j.box, sx = b.max.x - b.min.x, sz = b.max.z - b.min.z, sp = .34 / o.s, nx = Math.floor(sx / sp), nz = Math.floor(sz / sp), total = 2 * (nx + nz), top = b.max.y + .5, o3 = V(), dn = V(0, -1, 0);
    const probe = (x, z) => { o3.set(x, top, z).applyMatrix4(o.matrix); const g = W.height(o3.x, o3.z), h = W.col.raycast(o3, dn, o3.y - g - 1.7, { terrain: false, filter: j.f }); return h && h.normal.y > .1 ? { p: h.point, g } : null; };
    const until = performance.now() + ms; while (j.i < total && performance.now() < until) { const i = j.i++, k = i < 2 * nx ? i >> 1 : i - 2 * nx >> 1, far = i & 1, alongX = i < 2 * nx, t = (k + .5 + R(-.3, .3)) * sp; let a = 0, hit = null; const at = e => alongX ? probe(b.min.x + t, far ? b.max.z - e : b.min.z + e) : probe(far ? b.max.x - e : b.min.x + e, b.min.z + t); for (let e = .04; e < 1.7; e += .3) { const h = at(e); if (h) { hit = h; let lo = a, hi = e; for (let q = 0; q < 4; q++) { const m = (lo + hi) / 2, h2 = at(m); if (h2) { hi = m; hit = h2; } else lo = m; } break; } a = e; }
      if (!hit) continue; const f = W.col.ground(hit.p.x, hit.p.y - .95, hit.p.z, 0, 14), gy = f && f.point.y > hit.g ? f.point.y : hit.g; if (hit.p.y - gy > 1.5) j.out.push(hit.p.x, hit.p.y - .06, hit.p.z, Math.max(gy, W.water)); }
    if (j.i >= total) { this.edges.set(o, j.out); this.job = null; return true; } return false;
  }
  updateEaves(p) {
    this.houses ??= this.G.world.objects.filter(o => o.collider && EAVED.test(o.name)); if ((this.seekT = (this.seekT ?? 0) - 1) < 0 || !this.job) { this.seekT = 20; const all = this.houses.map(o => [o, o.pos.distanceToSquared(p)]).filter(e => e[1] < 34 * 34).sort((a, b) => a[1] - b[1]).map(e => e[0]); this.nearH = all; }
    if (this.job) this.edge(this.job.o, .5); else { const miss = this.nearH.find(o => !this.edges.has(o)); if (miss) this.edge(miss, .5); } const near = this.nearH.filter(o => this.edges.has(o));                  // half a millisecond a frame until every roof around is known
    const key = near.map(o => o.name + o.i).join(); if (key === this.near) return; this.near = key; let n = 0; for (const o of near) { const e = this.edges.get(o); for (let i = 0; i < e.length && n < EAVES; i += 4, n++) { this.ea.setXYZW(n, e[i], e[i + 1], e[i + 2], (Math.abs(e[i] * 7.31 + e[i + 2] * 3.17)) % 1); this.eb.setXYZW(n, e[i + 3], this.snowy(e[i], e[i + 3], e[i + 2]) ? 1 : 0, (Math.abs(e[i] * 2.7 + e[i + 2] * 9.1)) % 1, .02 + .98 * ((Math.abs(e[i] * 13.7 + e[i + 2] * 5.3)) % 1)); } } this.en = n; this.ea.needsUpdate = this.eb.needsUpdate = true; this.eaves.geometry.instanceCount = n;
  }
  updateHero(dt, k) {
    const P = this.G.player, B = P?.actor?.bones, open = k > .05 && this.over === null && P && !P.room && !P.inWater && B?.head && P.pos.distanceToSquared(this.G.camera.position) < 200; this.hero.visible = !!open && this.on; if (!open) return; const hat = P.actor.hat?.visible ?? true;
    this.spots.forEach((s, i) => { s.t += dt / s.T; if (s.t >= 1) { if (Math.random() > k * 1.1) { s.t = .999; this.hp.setW(i, -1); return; } s.t = 0; s.T = R(.20, .32); const m = Math.random(); if (hat && m < .72) { const a = R(0, 6.283), r = Math.sqrt(Math.random()) * .27; s.hat = true; s.bone = B.head; s.l.set(Math.cos(a) * r, .30 - r * .52, Math.sin(a) * r); } else { const L = m < .86 ? 'L' : 'R'; s.hat = false; s.bone = B['upperarm_' + L] ?? B.chest ?? B.head; s.l.set(R(-.11, .11), .055, R(-.10, .08)); if (Math.random() < .35) { s.bone = B.head; s.l.set(R(-.08, .08), .19, R(-.09, .07)); }; } }
      T1.setFromMatrixPosition(s.bone.matrixWorld); if (s.hat) { T2.copy(s.l).applyQuaternion(s.bone.getWorldQuaternion(Q1)); T1.add(T2); } else T1.add(s.l); this.hp.setXYZW(i, T1.x, T1.y, T1.z, s.t); }); this.hp.needsUpdate = true;
  }

  update(dt, cam) {
    const { G, U, u } = this, w = G.weather, k = this.k = this.on ? clamp(w?.v?.rain ?? 0, 0, 1) : 0, P = G.player, p = P?.pos ?? cam.position, D = U.uWindDir.value, q = G.quality.snow ?? 1, t = U.uTime.value; U.uRain.value = k; u.uC.value.copy(cam.position); u.uPx.value = 1.05 / Math.max(200, u.uRes.value.y); if (P) u.uHero.value.set(p.x, p.y + 1.05, p.z, 1);
    if (w?.v && this.instant !== w.stamp) { this.instant = w.stamp; if (w.stamp) { const r = w.name === 'rain'; U.uRainWet.value = r ? 1 : 0; U.uPud.value = r ? .9 : 0; U.uBodyWet.value = r ? .8 : 0; this.drip = r ? 1 : 0; } }     // Weather.force(name, true)
    // ---- wet within a minute, dry in five or six (sooner in the sun)
    const sun = (1 - (w?.v?.sun ?? 0)) * (1 - U.uNight.value), to = (x, up, down) => { x.value = clamp(x.value + (k > .06 ? dt * k / up : -dt / down * (1 + .8 * sun)), 0, 1); }; to(U.uRainWet, 50, 330); to(U.uPud, 85, 480); const open = this.over === null && !P?.room; U.uBodyWet.value = clamp(U.uBodyWet.value + (k > .06 && open ? dt * k / 45 : -dt / (P?.room ? 60 : 160)), 0, 1); this.drip = clamp(this.drip + (k > .06 ? dt * k / 14 : -dt / 110), 0, 1); u.uDrip.value = this.drip * this.drip;
    const g = this.gust(p), wind = (.4 + U.uWind.value * 1.35) * (.7 + .55 * g); this.vel.set(D.x * wind, -8.6, D.y * wind); if (k > .004) { this.fall += dt * 8.6; this.drift.x += D.x * wind * dt; this.drift.y += D.y * wind * dt; } else if (this.fall) { this.fall = 0; this.drift.set(0, 0); } u.uFall.value = this.fall;
    for (const m of this.streaks) { m.visible = k > .01; m.geometry.instanceCount = Math.floor(m.userData.max * (.35 + .65 * k) * q); } this.crowns.visible = k > .03; this.crowns.geometry.instanceCount = Math.floor(this.crowns.userData.max * q); this.eaves.visible = this.on && this.drip > .02 && this.en > 0; this.drops.visible = this.on && t - this.lastDrop < 1; if (this.drip > .01) this.updateEaves(cam.position); this.updateHero(dt, k);
    if (G.state !== 'play') return;
    // ---- what the others need to know
    if (k > .08 !== this.wasOn && (k > .08 || k < .03)) { this.wasOn = k > .08; G.events.emit(this.wasOn ? 'rainStart' : 'rainStop', { k }); }
    if ((this.look -= dt) < 0) { this.look = .3; if (k > .02 || this.drip > .02) { const h = G.world.col.raycast(T1.set(p.x, p.y + 1.95, p.z), UPV, 12, { terrain: false, filter: it => it.kind !== 'door' && !/^(pine|cedar|bare|maple|persimmon|plum|bamboo)/.test(it.kind ?? '') }), kind = h?.item?.kind ?? null; this.over = h ? ROOF[Object.keys(ROOF).find(n => kind?.startsWith(n))] ?? 'wood' : null; } else this.over = null;
      const s = this.over ?? (P?.inWater || G.world.height(p.x + 3, p.z) < G.world.water || G.world.height(p.x - 3, p.z) < G.world.water || G.world.height(p.x, p.z - 3) < G.world.water || G.world.height(p.x, p.z + 3) < G.world.water ? 'water' : 'open'), key = k > .05 ? s + !!P?.room + Math.round(k * 4) : ''; if (key !== this.overKey) { this.overKey = key; G.events.emit('rainOn', { surface: key ? s : null, room: !!P?.room, k }); } }
    if (this.drip > .05 && this.en && (this.dripT -= dt) < 0) { this.dripT = R(.25, .9) / (.3 + this.drip); let best = -1, bd = 36; for (let i = 0; i < 24; i++) { const j = Math.random() * this.en | 0, d = (this.ea.getX(j) - p.x) ** 2 + (this.ea.getZ(j) - p.z) ** 2; if (d < bd) { bd = d; best = j; } } if (best >= 0) G.events.emit('drip', { pos: V(this.ea.getX(best), this.eb.getX(best), this.ea.getZ(best)) }); }
    const gk = g * U.uWind.value; if (g > .62 && this.gk <= .62 && gk > .45) G.events.emit('gust', { pos: V(p.x, p.y, p.z), k: clamp(gk / 1.6, 0, 1) }); this.gk = g;
  }
}
const T1 = V(), T2 = V(), Q1 = new THREE.Quaternion();
