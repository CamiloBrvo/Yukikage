// The look: mist that lies in the hollows and glows around lamps, dark places where the sky does not reach, the grade of each hour, camera motion blur.
// post.js calls shade() after its half-size pass, compose() after its composite and blur() after the flakes, and prints GRADE into its last pass; render.js creates it and calls update(). Bench and patches: tools/look-lab.mjs
import * as THREE from 'three';
import { U, NOISE, ATMO, LAMPS } from './materials.js';
const { lerp, clamp, smoothstep } = THREE.MathUtils, v = x => ({ value: x }), V2 = () => v(new THREE.Vector2()), V3 = (...a) => v(new THREE.Vector3(...a)), V4 = (...a) => v(new THREE.Vector4(...a));

/** last pass: AgX (the curve of three.js, Rec.2020 inside), then the grade. x: light of the scene, exposed. Returns what the screen shows (gamma 2.2).
 *  uLookS: how much brighter the sunlit snow gets, how far violet is pulled to cold grey (rain or heavy cloud at dusk), light level where sunlit snow begins
 *  uLookA: exposure, contrast, strength of cold colours, strength of warm ones ; uLookB: tint of the shadows, their lift ; uLookC: tint of the lights, ceiling of the whites
 *  uLookK: how much of the colour (x) and of the light (y) of the first picture of the game is kept: AgX and the mist bring relief and distance, the painted palette of the hour brings hue and saturation */
export const GRADE = /* glsl */`uniform float uLook; uniform vec3 uLookS; uniform vec4 uLookA, uLookB, uLookC; uniform vec2 uLookK;
vec3 agx(vec3 c, float con){ const mat3 IN = mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859), OUT = mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405);
  const mat3 TO = mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956), BACK = mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
  c = IN*(TO*max(c,vec3(0.))); c = clamp((log2(max(c,vec3(1e-10)))+12.47393)/16.500069, 0., 1.); vec3 a = c*c, b = a*a; c = 15.5*b*a-40.14*b*c+31.96*b-6.868*a*c+.4298*a+.1191*c-.00232;
  c = pow(max(c,vec3(0.)), vec3(con)); return max(BACK*pow(max(OUT*c,vec3(0.)), vec3(2.2)), vec3(0.)); }
vec3 lookFirst(vec3 x){ vec3 c = clamp((x*(2.35*x+.05))/(x*(2.25*x+.62)+.13),vec3(0.),vec3(1.)); float l = dot(c,vec3(.3,.59,.11)); c.g += max(min(c.r,c.b)-c.g,0.)*(.45+.5*uNight)*(1.-uIn);      // the curve and the grade of post.js, line for line
  float w = smoothstep(.0,.25,c.r-c.b), sh = (1.-smoothstep(0.,.55,l))*(1.-w); c = mix(c, c*vec3(.86,.99,1.16), sh*.75*(1.-uIn*.8)*(1.-.65*uNight)); c.g *= 1.-.075*w*smoothstep(.25,.0,c.r-c.g-.12)*uIn-.02*w; c = mix(c, c*vec3(1.035,.975,1.03), uDusk*.8*(1.-uIn)); c = mix(vec3(dot(c,vec3(.3,.59,.11))), c, 1.08);
  c = pow(max(c,vec3(0.)), vec3(1./2.2)); c += vec3(.006,.012,.030)*uNight*(1.-l)*(1.-uIn*.7); return mix(c, c*c*(3.-2.*c), .30); }
vec3 lookGrade(vec3 x){ vec3 first = lookFirst(x); x.g += max(min(x.r,x.b)-x.g,0.)*.6*(1.-uIn);
   vec3 c = pow(agx(x*uLookA.x, uLookA.y), vec3(1./2.2)); { vec3 o = pow(clamp((x*(2.35*x+.05))/(x*(2.25*x+.62)+.13),vec3(1e-4),vec3(1.)), vec3(1./2.2)); float w = smoothstep(.18,.55,(o.r-o.b)/o.r)*step(o.g,o.r), f = clamp((o.g-o.b)/max(o.r-o.b,1e-3),0.,1.); c.b = mix(c.b, c.r*o.b/o.r, .75*w); c.g = mix(c.g, c.b+(c.r-c.b)*f, .9*w); }      // AgX turns amber to salmon: lamps take back the hue they had under the old curve, for which they were painted
  float l = dot(c, vec3(.3,.59,.11)), hi = max(c.r,max(c.g,c.b)), k = (c.r-max(c.b,c.g*.55))/max(hi,.04);
  float warm = smoothstep(.16,.50,k); c = mix(vec3(l), c, mix(uLookA.z, uLookA.w, warm));                          // the scene is cold and quiet; lanterns, vermilion and maples keep their colour
  c *= mix(mix(uLookB.rgb, uLookC.rgb, smoothstep(.10,.75,l)), vec3(1.), warm*.8); c += uLookB.a*(1.-l)*(1.-l)*vec3(.80,.95,1.25);
  { const vec3 W = vec3(.3,.59,.11); float a = max(dot(c,W),1e-3), b = max(dot(first,W),1e-3); vec3 h = mix(c/a, first/b, uLookK.x); c = h*mix(a, b, uLookK.y); }      // hue and saturation of the first picture on the relief of this one
  if (uLookS.y > .01) { float g = c.g+max(min(c.r,c.b)-c.g,0.), a = max(1.-smoothstep(-.02,.09,c.r-c.b), smoothstep(-.03,.02,c.b-c.g))*(1.-warm)*uLookS.y; vec3 W = vec3(.3,.59,.11), q = vec3(min(c.r,g*.91), g, clamp(c.b,g*1.09,g*1.17)); q *= dot(c,W)/max(dot(q,W),1e-3); c = mix(c, q, a); }      // wet evenings: cold grey-blue, no mauve
  c *= 1.+uLookS.x*smoothstep(uLookS.z,uLookS.z+.20,l)*(1.-warm);                                               // the sun on snow stands out from the shade, which is left alone
  float m = max(c.r,max(c.g,c.b)), s = uLookC.a-.16; if (m > s) c *= (s+(m-s)/(1.+(m-s)*1.9))/m; return c; }          // snow keeps its relief: whites lean on a ceiling
`;
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const REC = /* glsl */`uniform sampler2D tDepth; uniform mat4 uInvVP; uniform vec3 uCam; uniform vec2 uNF, uFull; uniform sampler2D tZ;
float linZ(float d){ float z = d*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); } vec3 worldAt(vec2 uv, float d){ vec4 p = uInvVP*vec4(uv*2.-1., d*2.-1., 1.); return p.xyz/p.w; }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056,.00583715)))); } vec2 snap(vec2 u){ return (floor(u*uFull-.25)+.5)/uFull; }
`;
const MAP = 256, IN = new THREE.Vector2(.5, .5);

/** seen from above, 4 m a point: R height of the ground or of the water, G how much mist gathers there (hollows, water, alleys between houses) */
function groundMap(W) {
  const { S, N, field } = W, h = new Float32Array(MAP * MAP), wet = new Float32Array(MAP * MAP), wall = new Float32Array(MAP * MAP), at = (x, z) => [Math.round((x / S + .5) * MAP - .5), Math.round((z / S + .5) * MAP - .5)], st = (N - 1) / MAP;
  for (let j = 0; j < MAP; j++) for (let i = 0; i < MAP; i++) { let s = 0; for (const a of [.25, .75]) for (const b of [.25, .75]) s += field[(Math.min(N - 1, Math.round((j + a) * st)) * N + Math.min(N - 1, Math.round((i + b) * st))) * 4]; s /= 4; const w = W.water ?? 0; h[j * MAP + i] = Math.max(s, w); if (s < w - .05) wet[j * MAP + i] = 1; }
  const L = W.layout ?? {}, blob = (A, x, z, r, k) => { const [ci, cj] = at(x, z), n = Math.ceil(r * MAP / S) + 1; for (let j = Math.max(0, cj - n); j <= Math.min(MAP - 1, cj + n); j++) for (let i = Math.max(0, ci - n); i <= Math.min(MAP - 1, ci + n); i++) { const d = Math.hypot((i + .5) / MAP * S - S / 2 - x, (j + .5) / MAP * S - S / 2 - z); A[j * MAP + i] += k * Math.max(0, 1 - d / r) ** 1.5; } };
  for (const r of L.rivers ?? []) for (let i = 0; i < r.pts.length; i += 5) blob(wet, r.pts[i][0], r.pts[i][1], 9, .8);
  for (const w of L.waters ?? []) if (w.c) blob(wet, w.c[0], w.c[1], Math.max(...w.r), 1);
  for (const [n, list] of Object.entries(L.objects ?? {})) if (/^(machiya|minka|storehouse|teahouse|gassho|dojo|hall|bathhouse)/.test(n)) for (const o of list) blob(wall, o[0], o[2], 15, .75);
  const blur = (A, r) => { let s = A; for (const [dx, dz] of [[1, 0], [0, 1]]) { const o = new Float32Array(MAP * MAP); for (let j = 0; j < MAP; j++) for (let i = 0; i < MAP; i++) { let t = 0; for (let k = -r; k <= r; k++) t += s[clamp(j + dz * k, 0, MAP - 1) * MAP + clamp(i + dx * k, 0, MAP - 1)]; o[j * MAP + i] = t / (2 * r + 1); } s = o; } return s; };
  const low = blur(blur(h, 5), 5), soft = blur(wet, 2), D = new Uint16Array(MAP * MAP * 4), half = THREE.DataUtils.toHalfFloat;
  for (let i = 0; i < MAP * MAP; i++) { const hollow = clamp((low[i] - h[i]) / 5, -.6, 1), g = clamp(.34 + .55 * hollow + .75 * Math.min(1, soft[i]) + .34 * Math.min(1.3, wall[i]), .10, 1.5); D[i * 4] = half(h[i]); D[i * 4 + 1] = half(g); D[i * 4 + 3] = half(1); }
  const t = new THREE.DataTexture(D, MAP, MAP, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
/** soft noise that tiles: two channels, 128 points, five octaves */
function noiseMap() {
  const n = 128, A = new Uint8Array(n * n * 4); let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let c = 0; c < 2; c++) { const s = new Float32Array(n * n); let amp = 1; for (let f = 4; f <= 64; f *= 2) { const g = Array.from({ length: f * f }, rnd); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * f, w = y / n * f, i = Math.floor(u), j = Math.floor(w), a = (u - i) ** 2 * (3 - 2 * (u - i)), b = (w - j) ** 2 * (3 - 2 * (w - j)), q = (p, r) => g[(r % f) * f + (p % f)]; s[y * n + x] += amp * lerp(lerp(q(i, j), q(i + 1, j), a), lerp(q(i, j + 1), q(i + 1, j + 1), a), b); } amp *= .52; }
    let lo = 1e9, hi = -1e9; for (const x of s) { lo = Math.min(lo, x); hi = Math.max(hi, x); } for (let i = 0; i < n * n; i++) { A[i * 4 + c] = (s[i] - lo) / (hi - lo) * 255; A[i * 4 + 3] = 255; } }
  const t = new THREE.DataTexture(A, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

export class Look {
  constructor(G, post) {
    this.G = G; this.post = post; this.on = { mist: true, ao: true, contact: true, grade: true, blur: true }; this.calm = matchMedia('(prefers-reduced-motion: reduce)'); this.drift = new THREE.Vector2(); this.prev = new THREE.Matrix4(); this.last = new THREE.Vector3(); this.fresh = 0;
    const F = post.mFinal.uniforms; F.uLook = v(1); F.uLookA = V4(1, 1, 1, 1); F.uLookB = V4(1, 1, 1, 0); F.uLookC = V4(1, 1, 1, .95); F.uLookS = V3(0, 0, .56); F.uLookK = V2();
    const S = post.shared, mk = (fragmentShader, uniforms, defines = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms: { ...U, tDepth: S.tDepth, uInvVP: S.uInvVP, uCam: S.uCam, uNF: S.uNF, uFull: this.uFull ??= V2(), tZ: this.tZ ??= v(null), ...uniforms }, defines, depthTest: false, depthWrite: false });
    this.mZ = mk(`varying vec2 vUv; ${REC} void main(){ gl_FragColor = vec4(linZ(texture2D(tDepth, snap(vUv)).r),0.,0.,1.); }`, {});      // distance at a quarter of the size: all that is wide and soft reads this one
    this.mMist = mk(/* glsl */`varying vec2 vUv; ${REC}${NOISE}${ATMO}${LAMPS} uniform highp sampler2DShadow tShadow; uniform mat4 uShadowM; uniform sampler2D tG, tN, tSky; uniform float uMistSky; uniform vec3 uMistCol, uMistSun, uMistLamp; uniform vec4 uMistP; uniform vec2 uDrift; uniform float uSize;
      float lit(vec3 p){ vec4 c = uShadowM*vec4(p,1.); if (any(lessThan(c.xy,vec2(0.)))||any(greaterThan(c.xy,vec2(1.)))||c.z>1.) return .7; return texture(tShadow, vec3(c.xy, c.z-.001)); }
      void main(){ vec2 u0 = snap(vUv); float d = texture2D(tDepth, u0).r; vec3 V = worldAt(u0, d)-uCam; float L = length(V); V /= L; vec3 far = textureLod(tSky, skyUV(normalize(vec3(V.x,max(V.y,.045),V.z))), 4.).rgb*uMistSky; float T = min(L, 150.),      // far mist is the sky seen in that very direction, near mist the light that falls on the snow
           n = ign(gl_FragCoord.xy), mu = max(dot(V,uSunDir),0.), tr = 1.; vec3 sum = vec3(0.), sun = uMistSun*(.10+.55*pow(mu,3.)+1.5*pow(mu,18.));
        for(int i=0;i<STEPS;i++){ float s = (float(i)+n)/float(STEPS), t = s*s*T, dt = 2.*s*T/float(STEPS); vec3 p = uCam+V*t; vec2 g = texture2D(tG, p.xz/uSize+.5).rg; float h = p.y-g.r; if (h > uMistP.y*7.+12.) continue;
          float a = texture2D(tN, (p.xz+uDrift)*.0135+p.y*.012).r, b = texture2D(tN, (p.xz-uDrift*.6)*.047+vec2(p.y*.09,-p.y*.06)).g, f = smoothstep(.30,.78,a*.62+b*.38);      // banks and shreds, sheared with height so that layers show
          float rho = uMistP.x*g.g*exp(-max(h-(a-.5)*uMistP.y*1.6,0.)/uMistP.y)*(.22+1.75*f) + uMistP.z*exp(-max(h,0.)/11.)*(.7+.6*a); rho *= smoothstep(2.5, uMistP.w, t);
          vec3 c = mix(uMistCol, far, smoothstep(20.,90.,t))+sun*lit(p); if (t < 60.) { vec3 D; float nr; c += lampAt(p, 0., D, nr)*uMistLamp*smoothstep(60.,40.,t); } float e = exp(-rho*dt); sum += tr*(1.-e)*c; tr *= e; }
        gl_FragColor = vec4(sum, tr); }`, { tShadow: v(null), uShadowM: v(null), tG: v(groundMap(G.world)), tN: v(noiseMap()), uMistCol: V3(), uMistSky: v(1), uMistSun: V3(), uMistLamp: V3(), uMistP: V4(.02, 2, .002, 5), uDrift: v(this.drift), uSize: v(G.world.S) }, { STEPS: 12 });
    this.mSoft = mk(/* glsl */`varying vec2 vUv; ${REC} uniform sampler2D tA; uniform vec2 uPx; void main(){ float z = texture2D(tZ,vUv).r; vec4 s = vec4(0.); float w = 1e-4; for(int y=-1;y<=2;y++) for(int x=-1;x<=2;x++){ vec2 u = vUv+(vec2(x,y)-.5)*uPx; float q = texture2D(tZ,u).r, k = 1./(.06+abs(q-z)/z); s += texture2D(tA,u)*k; w += k; } gl_FragColor = s/w; }`, { tA: v(null), uPx: V2() });
    this.mDark = mk(/* glsl */`varying vec2 vUv; ${REC} uniform mat4 uVP; uniform float uProj, uAspect, uR, uAoK, uConK; uniform vec4 uFeet;
      void main(){ vec2 u0 = snap(vUv); float d = texture2D(tDepth, u0).r; vec3 P = worldAt(u0, d), V = P-uCam; float L = length(V); V /= L; float z = linZ(d), n = ign(gl_FragCoord.xy), ao = 0., con = 0.; if (L > 90.) { gl_FragColor = vec4(1.); return; } vec3 N = normalize(cross(dFdx(P), dFdy(P))); if (dot(N,V) > 0.) N = -N;
        if (uAoK > .01) { vec3 C = uCam-P; float a = n*6.283, sr = clamp(uR*uProj/z, .006, .20), j = ign(gl_FragCoord.yx+9.7); for(int i=0;i<8;i++){ float r = (float(i)+j)/8.; a += 2.39996; vec2 u = (floor((vUv+vec2(cos(a),sin(a)*uAspect)*sr*r)*uFull*.25)+.5)*4./uFull; vec3 q = C+(worldAt(u,1.)-uCam)*(texture2D(tZ,u).r/uNF.y); float l = length(q); ao += max(0.,dot(q/l,N)-.12)*smoothstep(uR*1.5,uR*.3,l); } ao = min(ao*.34,1.)*smoothstep(90.,45.,L); }      // the wide dark: eaves, alleys, the foot of walls
        if (uConK > .01 && L < 34.) { vec3 D = normalize(vec3(0.,1.,0.)+N*.35), o = P+N*(.012+.0025*z); float len = N.y > .5 ? .85 : 1.5; for(int i=0;i<7;i++){ float t = (float(i)+n)/7.; t *= .3+.7*t; vec4 c = uVP*vec4(o+D*t*len,1.); vec2 u = c.xy/c.w*.5+.5; if (any(lessThan(u,vec2(0.)))||any(greaterThan(u,vec2(1.)))) break; float dz = c.w-linZ(texture2D(tDepth,u).r); if (dz > .012+.004*z && dz < .55) con = max(con, 1.-t*.9); }      // the sky seen straight above: under a snow lip, a step, a tuft of grass
          con *= smoothstep(34.,18.,L); vec2 f = P.xz-uFeet.xz; con = max(con, uFeet.w*smoothstep(.3,.8,N.y)*exp(-dot(f,f)*7.)*smoothstep(.45,.05,abs(P.y-uFeet.y))); }
        vec3 h = P-uFeet.xyz; float own = 1.-.7*smoothstep(.62,.48,length(h.xz))*smoothstep(.05,.16,h.y)*step(h.y,2.);      // his own folds do not darken the hero
        gl_FragColor = vec4(1., 1.-ao*uAoK*own, 1., 1.-con*uConK*own); }`, { uVP: S.uVP, uProj: v(1), uAspect: v(1), uR: v(2), uAoK: v(.7), uConK: v(.5), uFeet: V4() });
    Object.assign(this.mDark, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.SrcAlphaFactor });
    this.mPut = mk(/* glsl */`varying vec2 vUv; ${REC} uniform sampler2D tM; uniform vec2 uQ; uniform vec4 uEdge; uniform vec3 uEdgeCol, uEdgeDir;
      void main(){ float dd = texture2D(tDepth,vUv).r, z = linZ(dd); vec4 s = vec4(0.); float w = 1e-4; vec2 h = vUv/uQ-.5, f = fract(h), b = (floor(h)+.5)*uQ; for(int i=0;i<4;i++){ vec2 o = vec2(float(i&1),float(i>>1)), u = b+o*uQ; float q = texture2D(tZ,u).r, g = (mix(1.-f.x,f.x,o.x)*mix(1.-f.y,f.y,o.y)+.02)/(.03+abs(q-z)/z); s += texture2D(tM,u)*g; w += g; } s /= w;
        // moonlight on the edge of the hero, on the side of the moon: his skirt and legs never melt into dark steps. uEdge: his feet, strength ; uEdgeDir: the moon in the view (x, y), his distance (z)
        if (uEdge.w > .001 && z < uEdgeDir.z+.12) { vec3 k = worldAt(vUv,dd)-uEdge.xyz; if (dot(k.xz,k.xz) < .36 && k.y > .06 && k.y < 1.95) { float e = 0.; for(int i=0;i<4;i++){ float sd = i < 2 ? 1. : -1.; vec2 o = vec2(sd, float(i&1)*.8-.15)*.0032*vec2(uFull.y/uFull.x,1.); e = max(e, smoothstep(.10,.38,linZ(texture2D(tDepth,vUv+o).r)-z)*clamp(.45+.8*sd*uEdgeDir.x,.12,1.)); } s.rgb += uEdgeCol*uEdge.w*e; } }
        gl_FragColor = s; }`, { tM: v(null), uQ: V2(), uEdge: V4(), uEdgeCol: V3(.024, .038, .068), uEdgeDir: V3() });
    Object.assign(this.mPut, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.SrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
    // plants have no collider: their middle models serve the test of covered(), built here, while the game loads
    const C = this.cov = { t: -1, hit: false, yaw: 0, at: new THREE.Vector3(9e9), shapes: {}, ms: 0, n: 0 }, t0 = performance.now(); for (const q of G.world.pools) if (/^(bush|berries|shrub|reeds|pine|cedar|bare|maple|persimmon|plum|bamboo)/.test(q.name)) { const L = G.world.lib[q.name].lods; C.shapes[q.name] = G.world.col.constructor.shape(L[Math.min(1, L.length - 1)].map(x => x.geometry)); } C.load = performance.now() - t0;
    // shutter open for 40 % of a frame at 60 Hz; the hero, who moves with the lens, stays sharp
    this.mMove = mk(/* glsl */`varying vec2 vUv; ${REC} uniform sampler2D tA; uniform mat4 uPrev; uniform vec4 uHero; uniform vec2 uRes2; uniform float uShut, uMax; void main(){ vec3 c = texture2D(tA,vUv).rgb; float d = texture2D(tDepth,vUv).r; vec3 P = worldAt(vUv,d); vec4 q = uPrev*vec4(P,1.); vec2 m = (vUv-(q.xy/q.w*.5+.5))*uShut; m *= smoothstep(.75,1.25,length((P-uHero.xyz)*vec3(1.,.8,1.))); float l = length(m*uRes2); if (q.w > .1 && l > .6) { m *= min(1., uMax*uRes2.x/l); float n = ign(gl_FragCoord.xy)-.5, z = linZ(d), w = 1.; for(int i=0;i<7;i++){ vec2 u = vUv+m*((float(i)+.5+n)/7.-.5); float k = smoothstep(-.35,-.05,(linZ(texture2D(tDepth,u).r)-z)/z); c += texture2D(tA,u).rgb*k; w += k; } c /= w; } gl_FragColor = vec4(c,1.); }`, { tA: v(null), uPrev: v(new THREE.Matrix4()), uHero: V4(), uRes2: V2(), uShut: v(.4), uMax: v(.014) });
  }
  /** motion blur: G.settings.motionBlur true | false ; not chosen = on, unless the system asks for less motion */
  get moving() { return this.on.blur && (this.G.settings.motionBlur ?? !this.calm.matches) && this.G.quality.name !== 'low'; }
  size(p) {
    if (this.w === p.w && this.h === p.h) return; this.w = p.w; this.h = p.h; for (const t of [this.rZ, this.rM, this.rN, this.rC]) t?.dispose(); const qw = Math.ceil(p.w / 4), qh = Math.ceil(p.h / 4), o = { type: THREE.HalfFloatType, depthBuffer: false }, near = { ...o, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter };
    this.rZ = new THREE.WebGLRenderTarget(qw, qh, { ...near, type: THREE.FloatType, format: THREE.RedFormat }); this.tZ.value = this.rZ.texture; this.rM = new THREE.WebGLRenderTarget(qw, qh, near); this.rN = this.rM.clone(); this.rC = null; this.uFull.value.set(p.w, p.h); this.mSoft.uniforms.uPx.value.set(1 / qw, 1 / qh); this.mPut.uniforms.uQ.value.set(1 / qw, 1 / qh); this.mDark.uniforms.uAspect.value = p.w / p.h; this.mMove.uniforms.uRes2.value.set(p.w, p.h);
  }
  far(p) { if (!this.done) p.pass(this.mZ, this.rZ); this.done = true; }
  /** once a frame. inside: 0 outdoors .. 1 the lens is in a room */
  update(dt, inside = 0) {
    const { G, post } = this, sky = G.sky, w = G.weather.v, n = U.uNight.value, dusk = sky.duskK, out = 1 - inside, F = post.mFinal.uniforms, cl = w.cloud, wd = U.uWindDir.value, sp = .25 + w.wind * 1.6; this.drift.x -= wd.x * sp * dt; this.drift.y -= wd.y * sp * dt;
    // grade
    const mix3 = (d, k, m) => lerp(lerp(d, k, dusk * (1 - n)), m, n), A = F.uLookA.value, B = F.uLookB.value, C = F.uLookC.value; F.uLook.value = this.on.grade ? 1 : 0;
    A.set(lerp(mix3(3.0, 2.5, 2.2) * lerp(1, .97, cl), 2.4, inside), lerp(mix3(1.82, 1.66, 1.56), 1.62, inside), lerp(mix3(.84, .84, .52), .95, inside), lerp(1.34, 1.12, inside));
    B.set(lerp(mix3(.92, .95, .86), 1, inside), lerp(mix3(.98, .95, .97), .97, inside), lerp(mix3(1.05, 1.07, 1.13), .93, inside), lerp(mix3(.012, .018, .026), .016, inside)); C.set(1, lerp(mix3(1, .985, 1), .99, inside), lerp(mix3(1.01, 1.01, 1.03), .96, inside), lerp(mix3(.955, .95, .91), .95, inside));
    const heavy = smoothstep(cl, .6, .85); F.uLookS.value.set(lerp(.07, .15, heavy) * (1 - n) * (1 - dusk * .6) * out, heavy * Math.min(1, dusk * 1.3) * out, lerp(.60, .50, heavy));
    const day = (1 - n) * (1 - dusk); F.uLookK.value.set(lerp(lerp(.95, .75, day), .30 * (1 - dusk), heavy * (1 - n)), lerp(.97, .30, Math.max(day, heavy * (1 - n)))).lerp(IN, inside);
    // mist: thin in clear weather, rain and snow (the planes must part, not vanish), full in misty weather and in the early morning, in between at dusk and at night when lamps light it
    // density of the banks, their height, thin haze everywhere, distance where it begins (the hero stays clear of it)
    const M = this.mMist.uniforms, wet = clamp((w.rain ?? 0) * 1.5, 0, 1), early = smoothstep(1 - Math.abs(sky.hours - 7.2) / 2.2, 0, 1) * (1 - wet), foggy = smoothstep(w.fog, .0062, .0100), thin = lerp(.4, 1, Math.max(foggy, early, (n * .7 + dusk * .2) * (1 - wet))); this.mistK = clamp(.50 + .32 * early + .10 * dusk + .22 * n + w.haze * .30, 0, 1.3) * thin * out; M.uMistP.value.set(.030 * this.mistK, 1.7 + w.haze * 1.6 + early, .0034 * (.6 + w.haze * .5) * thin * out, 15);
    // colour of the near banks: the light of the sky on the snow (blue at dusk and at night), as bright as the fog
    const f = U.uFogCol.value, s = U.uSky.value, lum = c => c.r * .3 + c.g * .59 + c.b * .11, g = lum(f) / Math.max(1e-4, lum(s)), blue = .7 * (1 - cl); M.uMistCol.value.set(lerp(f.r, s.r * g, blue), lerp(f.g, s.g * g, blue), lerp(f.b, s.b * g, blue)).multiplyScalar(lerp(1, .92, cl) * lerp(1, .64, Math.min(1, n + dusk * 1.2))); M.uMistSky.value = lerp(1, .96, cl);
    const sc = U.uSunCol.value; M.uMistSun.value.set(sc.r, sc.g, sc.b).multiplyScalar((sky.isDay ? .22 : .20) * (1 + dusk * .9)); M.uMistLamp.value.set(.150, .098, .052).multiplyScalar(lerp(.6, 1, Math.max(n, dusk * .8)));
    const D = this.mDark.uniforms, sunny = sky.sun.intensity / 3 * (1 - w.sun * .6), P = G.player; D.uAoK.value = this.on.ao ? lerp(lerp(1.1, .85, Math.max(n, dusk)), .8, inside) : 0; D.uR.value = lerp(2.1, 1.1, inside); D.uConK.value = this.on.contact ? lerp(lerp(.85, .62, clamp(sunny, 0, 1)), .55, inside) : 0; if (P) D.uFeet.value.set(P.pos.x, P.pos.y, P.pos.z, P.state === 'ground' ? .75 : 0);
    const steps = G.quality.name === 'low' ? 7 : G.quality.name === 'medium' ? 10 : 12; if (this.mMist.defines.STEPS !== steps) { this.mMist.defines.STEPS = steps; this.mMist.needsUpdate = true; }
  }
  /** would the long lens (camera.js) have a plant, a wall, a person or an animal just in front of it, over the lower part of the picture? Asked while the hero stands; a yes holds until he moves or the view turns */
  covered(dist) {
    const { G } = this, P = G.player, W = G.world, C = this.cov; if (C.hit && P.pos.distanceTo(C.at) < .4 && Math.abs(Math.sin((P.camYaw - C.yaw) / 2)) < .12) return true; const now = performance.now(); if (now - C.t < 250 && P.pos.distanceTo(C.at) < .4) return C.hit;
    C.t = now; C.at.copy(P.pos); C.yaw = P.camYaw; C.hit = false; const F = new THREE.Vector3(-Math.sin(P.camYaw), 0, -Math.cos(P.camYaw)), R = new THREE.Vector3(-F.z, 0, F.x), o = new THREE.Vector3(P.pos.x, P.pos.y + 1.5, P.pos.z).addScaledVector(R, .56).addScaledVector(F, -dist), tv = Math.tan(.3665), th = tv * G.camera.aspect, LEN = 1.9, near = [], d = new THREE.Vector3(), ray = new THREE.Ray(), inv = new THREE.Matrix4();
    const life = G.life, body = q => { const p = q.pos; if (!p || Math.abs(p.y - P.pos.y) > 2 || q === P) return false; const x = p.x - o.x, z = p.z - o.z, a = x * F.x + z * F.z; return a > -.3 && a < LEN && Math.abs(x * R.x + z * R.z) < Math.max(a, 0) * th + .35; }; if (life && [...(life.npcs ?? []), ...(life.animals ?? []), ...(life.cats ?? [])].some(body)) { C.hit = true; C.n = 'body'; }
    if (!C.hit) for (const p of W.pools) { if (!C.shapes[p.name]) continue; const S = p.sph; for (let i = 0; i < p.n; i++) { const x = S[i * 4] - o.x, y = S[i * 4 + 1] - o.y, z = S[i * 4 + 2] - o.z, r = S[i * 4 + 3] + LEN; if (x * x + y * y + z * z < r * r) near.push([p.name, new THREE.Matrix4().fromArray(p.mat, i * 16)]); } }
    let n = 0;
    if (!C.hit) for (const y of [-.95, -.62, -.3]) for (const x of [-.95, -.6, -.2, .2, .6, .95]) { if (n > 1) break; d.copy(F).addScaledVector(R, x * th); d.y += y * tv; d.normalize(); if (W.col.raycast(o, d, LEN) || near.some(([name, m]) => { ray.origin.copy(o); ray.direction.copy(d); ray.applyMatrix4(inv.copy(m).invert()); const h = C.shapes[name]?.bvh.raycastFirst(ray, THREE.DoubleSide, 0, LEN / m.getMaxScaleOnAxis()); return !!h; })) n++; }
    if (!C.hit) { C.n = n; C.hit = n > 1; } C.ms = Math.max(C.ms, performance.now() - now); return C.hit;
  }
  /** the dark places: multiplies ambient occlusion (green) and contact shadow (alpha) of post.rtA before they are blurred, so that blur, tints and lamps of post.js serve both */
  shade(p) { if (!p.ao || !(this.on.ao || this.on.contact)) return; this.size(p); this.far(p); this.mDark.uniforms.uProj.value = p.camera.projectionMatrix.elements[0] * .5; p.pass(this.mDark, p.rtA); }
  /** mist, laid over post.rtC */
  compose(p) {
    const sun = p.sun.shadow; if (!this.on.mist || !(this.mistK > .02) || !sun.map?.depthTexture) return; this.size(p); this.far(p); const u = this.mMist.uniforms; u.tShadow.value = sun.map.depthTexture; u.uShadowM.value = sun.matrix;
    p.pass(this.mMist, this.rM); this.mSoft.uniforms.tA.value = this.rM.texture; p.pass(this.mSoft, this.rN);
    const G = this.G, H = G.player, e = this.mPut.uniforms, on = H && G.state === 'play' && !G.freeCam && !H.room ? U.uNight.value : 0; e.uEdge.value.w = this.on.edge === false ? 0 : on; if (on) { const q = this.tmp ??= new THREE.Vector3(); q.copy(G.sky.lightDir).transformDirection(p.camera.matrixWorldInverse); const mx = q.x; q.set(H.pos.x, H.pos.y + 1, H.pos.z).applyMatrix4(p.camera.matrixWorldInverse); e.uEdge.value.set(H.pos.x, H.pos.y, H.pos.z, on); e.uEdgeDir.value.set(mx, 0, -q.z); }
    this.mPut.uniforms.tM.value = this.rN.texture; p.pass(this.mPut, p.rtC);
  }
  /** camera motion blur; swaps the image of post.js for a blurred one, and only when the view really moves */
  blur(p) {
    this.done = false;     const VP = p.shared.uVP.value, cam = p.shared.uCam.value, G = this.G, dt = Math.max(.004, G.dt || .016), jump = cam.distanceTo(this.last) > 1.5; let d = 0; for (let i = 0; i < 16; i++) d = Math.max(d, Math.abs(VP.elements[i] - this.prev.elements[i])); const go = this.force || (this.moving && this.fresh > 2 && !jump && d > .0016 && G.state === 'play');
    if (go) { if (!this.rC) this.rC = new THREE.WebGLRenderTarget(p.w, p.h, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); const u = this.mMove.uniforms; u.tA.value = p.rtC.texture; u.uPrev.value.copy(this.prev); u.uShut.value = .4 * Math.min(1.5, (1 / 60) / dt); const P = G.player?.pos; if (P) u.uHero.value.set(P.x, P.y + 1, P.z, 1); p.pass(this.mMove, this.rC); const t = p.rtC; p.rtC = this.rC; this.rC = t; }
    this.fresh = jump ? 0 : this.fresh + 1; this.prev.copy(VP); this.last.copy(cam); this.blurred = go;
  }
}
