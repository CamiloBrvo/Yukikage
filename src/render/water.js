// The lake and the koi pond. One surface at one level: what lies under it is the picture already drawn (a copy of colour and depth taken just before the water), bent, tinted by its depth and lit by moving caustics;
// what lies over it is a planar mirror, looked up along the reflected ray so that ripples stretch and break it the way water does. Thin ice with cracks, bubbles and loose plates near the shore, rings around swimmers and posts, mist at dawn and at night.
// The mirror draws only the part of the image where water shows, with its own culling and coarser models (MirrorPools).
import * as THREE from 'three';
import { U, NOISE, ATMO, LAMPS, AREA } from './materials.js';
import { waveMap, pebbleMap, obstacleMap, buildShore, buildMist } from './shore.js';
import { RIPPLES } from './rain.js';
const RINGS = 14, CELL = 4;

const FRAG = /* glsl */`
varying vec3 P; uniform mat4 uMirM, uVPm, uInvVP; uniform vec4 uMirR, uObsR; uniform float uTime, uSnow, uSnowing, uWind, uFS, uFN, uPlanar, uNight, uHas; uniform vec2 uWindDir, uCNF; uniform vec3 uSunCol, uSky, uDeep, uVP; uniform int uRN;
uniform sampler2D tField, tMir, tSky, tOcc, tWave, tPeb, tObs, tCol, tDep, tMirS; uniform vec4 uRing[${RINGS}];
${NOISE}${ATMO}${LAMPS}${RIPPLES} uniform float uRain;
float bedAt(vec2 q){ return texture2D(tField, (q/uFS+.5)*(uFN-1.)/uFN+.5/uFN).r; }
vec2 mirUV(vec3 R, float d){ vec4 m = uMirM*vec4(P+R*d,1.); return m.xy/max(m.w,.02); }
vec3 mirrorAt(vec2 uv, float lod){ uv = uMirR.zw-abs(uMirR.zw-uv); uv = clamp(uMirR.xy+abs(uv-uMirR.xy), uMirR.xy, uMirR.zw); vec3 c = lod < 1.95 ? texture2D(tMir,uv).rgb : vec3(0.); if (lod > .05) c = mix(c, texture2D(tMirS,uv).rgb, min(lod*.5,1.)); return min(c, vec3(9.)); }
// one sheet of waves: tile size, turn, drift. Adds its slope to g and the slope lost to distance to v
void sheet(vec2 q, float size, vec2 cs, vec2 dr, float a, inout vec2 g, inout float v){ vec2 u = vec2(cs.x*q.x+cs.y*q.y, -cs.y*q.x+cs.x*q.y)/size+dr; vec4 t = texture2D(tWave,u); g += a*vec2(cs.x*t.x-cs.y*t.y, cs.y*t.x+cs.x*t.y); v += a*a*max(t.w-dot(t.xy,t.xy)*.5, 0.); }
vec2 h22(vec2 p){ return vec2(h21(p), h21(p+vec2(41.3,17.9))); }
void main(){
  vec3 V = cameraPosition-P; float D = length(V); V /= D; vec2 q = P.xz, suv = gl_FragCoord.xy/uVP.xy; float zf = 1./gl_FragCoord.w, h = bedAt(q), dep = P.y-h, aa = zf*uVP.z/max(V.y,.04);          // aa: metres along the surface under one pixel
  float lap = .016*sin(uTime*.75+vnoise(q*.35)*9.)+.012*sin(uTime*1.27+q.x*.6-q.y*.8); if (dep < -.02) discard;
  // ---- waves
  float near = smoothstep(26.,6.,D), gust = vnoise(q*.028-uWindDir*uTime*.045)*.65+vnoise(q*.09-uWindDir*uTime*.09)*.35, breeze = mix(.22,1.15,smoothstep(.36,.70,gust))*(.55+uWind*.75); vec2 g = vec2(0.); float va = 0.; float t = uTime;
  sheet(q, 19.7, vec2(.914,.407), vec2(-.011,.004)*t, .0085*breeze, g, va); sheet(q, 11.3, vec2(.346,-.938), vec2(.013,.009)*t, .0090*breeze, g, va); vec2 gl0; sheet(q, 4.7, vec2(.990,-.139), vec2(-.035,-.012)*t, .0120*breeze, g, va);
  gl0 = g; if (D < 90.) sheet(q, 2.9, vec2(-.616,.788), vec2(-.041,.021)*t, .0125*breeze, g, va); else va += 1.6e-4*breeze*breeze; if (D < 30.) sheet(q, 1.03, vec2(.799,.602), vec2(.11,-.07)*t, .0105*breeze*near, g, va); va += 1.1e-4*breeze*breeze*(1.-near);
  vec2 g1 = g; float ob = 1.; vec2 ou = (q-uObsR.xy)*uObsR.z; if (D < 45.) { ob = texture2D(tObs,ou).r; if (ob < .98) { float e = .24*uObsR.z; vec2 od = vec2(texture2D(tObs,ou+vec2(e,0.)).r-texture2D(tObs,ou-vec2(e,0.)).r, texture2D(tObs,ou+vec2(0.,e)).r-texture2D(tObs,ou-vec2(0.,e)).r); float m = ob*1.5; g += od/max(length(od),.02)*sin(m*25.-uTime*2.3+vnoise(q*.8)*5.)*exp(-m*3.2)*smoothstep(1.4,.8,m)*.055*(.35+.65*breeze)*smoothstep(45.,18.,D); } }
  for (int i=0;i<uRN;i++){ vec4 r = uRing[i]; float s = uTime-r.z; if (s < 0. || s > 4.) continue; vec2 d = q-r.xy; float l = length(d), w = l-s*.95; if (abs(w) > 1.3) continue; g += d/max(l,.05)*sin(w*15.)*exp(-w*w*5.)*r.w*pow(1.-s/4.,1.5)*.115*smoothstep(0.,.35,s+.15); }
  if (uSnowing > .03 && D < 26.) for (int k=0;k<2;k++){ vec2 p = q*(2.3+float(k)*1.1)+float(k)*7.3, i = floor(p), f = fract(p)-.5; float r = h21(i+float(k)*3.), s = fract(uTime*(.35+r*.3)+r*9.); vec2 d = f-(vec2(h21(i+3.1),h21(i+8.7))-.5)*.5; float l = length(d); g += d/max(l,.01)*sin((l-s*.42)*46.)*smoothstep(.09,0.,abs(l-s*.42))*(1.-s)*.10*uSnowing*smoothstep(26.,10.,D)*step(r,.35+.5*uSnowing); }
  if (uRain > .02) { float rk = smoothstep(34.,10.,D); if (rk > 0.) g += rainRipples(q*.62,uTime,uRain)*.85*rk; va += uRain*(1.0e-4+6.5e-4*(1.-rk)); }
  float shal = smoothstep(.0,.5,dep); g *= mix(.35,1.,shal); gl0 += g-g1*mix(.35,1.,shal);

  // ---- ice: a sheet at the shore, cracked farther out, then loose plates
  float ice = 0., rim = 0., gap = 0., milk = 0., crack = 0.; vec2 tilt = vec2(0.); 
  if (dep < 1.2) { vec2 w = q+(vec2(vnoise(q*1.1),vnoise(q*1.1+7.))-.5)*.55+(vec2(vnoise(q*4.3),vnoise(q*4.3+3.))-.5)*.10, p = w*.72, ip = floor(p), fp = p-ip, best = vec2(0.), bc = vec2(0.); float d1 = 9.;
    for (int j=-1;j<=1;j++) for (int i=-1;i<=1;i++){ vec2 c = vec2(i,j), o = c+h22(ip+c)*.86+.07-fp; float d = dot(o,o); if (d < d1) { d1 = d; best = o; bc = c; } }
    float ed = 9.; for (int j=-2;j<=2;j++) for (int i=-2;i<=2;i++){ vec2 c = bc+vec2(i,j), o = c+h22(ip+c)*.86+.07-fp, df = o-best; if (dot(df,df) > 1e-4) ed = min(ed, dot(.5*(o+best), normalize(df))); } ed /= .72;                      // metres to the edge of the plate
    vec2 id = ip+bc, cc = q+best/.72; float dc = P.y-bedAt(cc), r = h21(id+5.5), lim = .50+(vnoise(cc*.21+3.)*.6+vnoise(cc*.63)*.4-.5)*1.4+(r-.5)*.34-.10*breeze; float on = step(dc, lim), loose = smoothstep(lim-.55, lim-.05, dc); gap = mix(.004,.085,loose*loose)*(.6+.8*r)+aa*.35; float e1 = ed-gap;
    ice = on*smoothstep(-.5*aa-.004, .5*aa+.004, e1); rim = on*smoothstep(.030+aa*.5,.0,abs(e1-.008))*loose*smoothstep(30.,8.,D); crack = on*(1.-loose)*smoothstep(.012+aa*.6,.0,ed)*.8; tilt = (vec2(h21(id+1.7),h21(id+9.1))-.5)*.020*loose*sin(uTime*(.5+r*.4)+r*9.); milk = r; }
  float wet = 1.-ice; g = g*wet+tilt*ice; va *= wet;
  vec3 N = normalize(vec3(-g.x,1.,-g.y));

  // ---- under the surface
  vec3 T0 = refract(-V, vec3(0.,1.,0.), .752), T1 = refract(-V, normalize(vec3(-gl0.x*wet,1.,-gl0.y*wet)), .752); float zs = texture2D(tDep,suv).r*2.-1., gapm = (2.*uCNF.x*uCNF.y/(uCNF.y+uCNF.x-zs*(uCNF.y-uCNF.x))-zf)/zf*D*V.y; float len = clamp(min(dep,gapm+.15),.03,1.6)/max(-T0.y,.3); vec4 a = uVPm*vec4(P+T1*len*1.6,1.), b = uVPm*vec4(P+T0*len*1.6,1.); vec2 off = (a.xy/a.w-b.xy/b.w)*.5; off *= smoothstep(.0,.25,dep); float od = length(off); off *= min(1., .06/max(od,1e-4));
  vec2 ruv = clamp(suv+off, vec2(.001), vec2(.999)); float zd = texture2D(tDep,ruv).r; vec4 bw = uInvVP*vec4(vec3(ruv,zd)*2.-1.,1.); bw.xyz /= bw.w; if (bw.y > P.y-.004 || dot(bw.xyz-P,V) > 0.) { ruv = suv; zd = texture2D(tDep,ruv).r; bw = uInvVP*vec4(vec3(ruv,zd)*2.-1.,1.); bw.xyz /= bw.w; }
  vec3 seen = min(texture2D(tCol,ruv).rgb, vec3(9.)); if (uHas < .5) { seen = uDeep; bw.xyz = P-vec3(0.,max(dep,0.),0.); } float wd = clamp(P.y-bw.y, 0., 6.), L1 = wd/max(-T0.y,.35);
  float occ = P.y-texture2D(tOcc, (q-uAreaC)/${AREA}.+.5).r, vis = smoothstep(-2.5,-.3,occ), sunY = max(uSunDir.y,0.); vec3 Ld; float nr; vec3 lp = lampAt(P, 0., Ld, nr); vec3 amb = uSky*mix(.5,1.,vis); float onBed0 = smoothstep(.16,.05,abs(bw.y-bedAt(bw.xz)));
  if (uHas > .5) { // the surfaces under water are already veiled with uDeep (materials.js): take that off where it is thin enough, then put on our own water
    float k = min(wd,mix(.28,1.5,onBed0)), v = exp(-k*1.15); vec3 cl = max((seen-uDeep*(1.-v))/(v*exp(-k*vec3(1.3,.85,.65))), vec3(0.)); seen = mix(seen, cl, smoothstep(70.,25.,D)); }
  float onBed = onBed0*smoothstep(1.9,.7,wd)*smoothstep(42.,18.,D);
  if (onBed > .01) { vec2 bq = bw.xz; float mx = smoothstep(.40,.60,vnoise(bq*.7)); vec4 pb = mix(texture2D(tPeb, bq*.37), texture2D(tPeb, vec2(bq.y,-bq.x)*.23+.37), mx); vec3 st = mix(vec3(.80,.92,1.0), vec3(1.22,1.0,.70), pb.g)*pb.r*1.85; st = mix(st, st*vec3(.72,.84,.58), .55*vnoise(bq*1.7+9.)); seen = mix(seen, (seen*.55+.035*amb+uSunCol*.012*sunY)*st*2.0, onBed*.92); }
  if (wd < 2.2 && D < 40.) { vec2 cq = bw.xz*.30; float c1 = texture2D(tWave, cq+uTime*vec2(.017,.011)).b, c2 = texture2D(tWave, cq.yx*1.27-uTime*vec2(.013,.019)).b, c = 1.-abs(c1+c2)*.42; c = pow(max(c,0.),6.); seen *= 1.+(c*1.7-.30)*smoothstep(.02,.25,wd)*smoothstep(1.7,.4,wd)*smoothstep(40.,15.,D)*(1.-ice*.7)*clamp(max(uSunCol.g,0.)*sunY*1.2,.0,1.)*vis; }
  float murk = 1.-exp(-L1*mix(.42,.85,smoothstep(.2,1.4,wd))); vec3 scat = mix(vec3(.064,.072,.046), vec3(.010,.023,.048), smoothstep(.25,2.3,wd))*(amb*1.15+uSunCol*.16*sunY*vis+lp*.10);
  vec3 body = seen*exp(-L1*vec3(.95,.64,.72))*(1.-murk*.55)+scat*murk;

  // ---- over the surface
  float sg = sqrt(va+2e-6), nv = max(dot(N,V),.0); nv = max(mix(V.y,nv,.75)+sg*.6,.015); float F = .02+.98*pow(1.-nv,4.6); vec2 vh = normalize(V.xz+1e-5); vec3 R = reflect(-V,N), ref; R.y = max(abs(R.y),.004); vec3 sky = texture2D(tSky, skyUV(normalize(R)), sg*28.).rgb;
  if (uPlanar > .9) { float far = mix(7.,80.,smoothstep(3.,70.,D)); float sp = sg*3.6+ice*(.012+.014*milk); vec3 da = vec3(vh.x,0.,vh.y)*sp, ra = reflect(-V,normalize(N-da)), rb = reflect(-V,normalize(N+da)); ra.y = max(ra.y,.004); rb.y = max(rb.y,.004); vec2 ua = mirUV(ra,far), st = (mirUV(rb,far)-ua)/6.; float lod = clamp(log2(length(st*vec2(textureSize(tMir,0)))*1.1), 0., 2.);
    ref = vec3(0.); float W = 0.; for (int i=0;i<7;i++){ float k = float(i)-3., w = exp(-k*k*.22); ref += mirrorAt(ua+st*float(i), lod)*w; W += w; } ref /= W;
    if (uNight > .05 && ice < .5) { vec3 lg = vec3(0.); float w2 = 0., jt = ign2(gl_FragCoord.xy)-.5; for (int i=0;i<10;i++){ float k = (float(i)+.7+jt*.8)/10., w = exp(-k*2.1); vec3 r = reflect(-V,normalize(N-vec3(vh.x,0.,vh.y)*k*.12)); r.y = max(r.y,.004); vec3 m = mirrorAt(mirUV(r,far), 2.); lg += m*smoothstep(.75,2.2,max(m.r,m.g))*w; w2 += w; }   // lanterns: every small wave between here and there catches them, so they draw a long broken path
      ref += lg/w2*1.5*uNight*(1.-ice); } } else ref = sky;
  vec3 H = normalize(V+uSunDir); float s2 = va*2.+.00035, th = max(1.-H.y*H.y,0.); vec3 HN = H-N*dot(H,N); float gl = exp(-dot(HN,HN)/s2)/s2*.010; vec3 glint = uSunCol*min(gl,14.)*F*vis*wet;
  vec3 c = body*(1.-F)+ref*F*.96+glint;
  c *= 1.-.45*smoothstep(.10,.0,ob*1.5)*(1.-ice)*step(ob,.5);                                                                                                                 // dark ring where things stand in the water

  // ---- ice, snow on it, wet edge
  if (ice+rim > .002) { vec3 lit = amb*1.0+uSunCol*.30*sunY*vis+lp*.24; vec2 pv = V.xz/max(V.y,.22); float cl = vnoise(q*2.3)*.55+vnoise(q*7.1)*.45, bub = 0., deepc = 0.;
    float fine = smoothstep(16.,5.,D); if (fine > .01) { for (int k=0;k<3;k++){ float z = .03+.045*float(k); vec2 u = (q-pv*z)*(5.5+2.*float(k))+float(k)*3.7, i = floor(u), f = fract(u)-.5; float r = h21(i); if (r > .45+.75*vnoise(i*.31+float(k)*4.)) { vec2 o = (h22(i+2.)-.5)*.6; float rd = .05+.17*h21(i+6.3), l = length((f-o)*vec2(1.,1.15)); bub += (smoothstep(rd,rd-.05,l)*.30+smoothstep(.035,.0,abs(l-rd*.9))*.55)*(1.-.25*float(k)); } }
      for (int k=0;k<4;k++){ float z = float(k)*.009; vec2 u = q-pv*z; float l = abs(vnoise(u*1.05+vnoise(u*2.7)*.55+4.)-.5); deepc += smoothstep(.010,.0,l)*(1.-float(k)*.24)*.55; l = abs(vnoise(u*2.4+vnoise(u*5.)*.4+14.)-.5); deepc += smoothstep(.010,.0,l)*.20*(1.-float(k)*.24)*smoothstep(.45,.7,vnoise(q*.9+2.)); } bub *= fine; deepc *= fine; } 
    float white = clamp(.13+.30*milk*cl+crack*.75+deepc*.22+bub*.45, 0., 1.); vec3 ic = mix(body*vec3(.80,.95,1.0)*.92, vec3(.50,.64,.74)*lit, white); float Fi = .03+.97*pow(1.-max(V.y,.02),5.); ic = ic*(1.-Fi*.8)+ref*Fi*.80+glint*0.;
    vec3 HI = H-vec3(0.,1.,0.)*H.y; ic += uSunCol*exp(-dot(HI,HI)/.004)*2.2*Fi*vis; float dust = smoothstep(.50,.74, vnoise(q*.55+9.)*.55+vnoise(q*1.9)*.30+vnoise(q*9.)*.15+uSnow*.16+(.30-dep)*.55); ic = mix(ic, vec3(.80,.855,.93)*(.93+.10*cl)*lit*1.06, dust*.94);
    c = mix(c, ic, ice); c += vec3(.60,.72,.82)*lit*rim*(.12+.40*vnoise(q*3.3+5.)); }
  float edge = smoothstep(.0,.03+aa*.5,dep+lap*wet-.012); vec4 fg = fogAt(P); gl_FragColor = vec4(mix(c, fg.rgb, fg.a), edge);
}`;

/** the models as the mirror sees them: same instances, culled by the mirror's own narrow view, one level coarser with distance */
class MirrorPools {
  constructor(G) {
    this.G = G; const box = new THREE.Box3(); this.list = []; for (const p of G.world.pools) { if (p.lods[0].meshes[0]?.layers.mask !== 1) continue; const n = p.n, one = new THREE.InstancedBufferAttribute(new Float32Array(n).fill(1), 1);
      const lods = p.lods.map(L => { const im = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16).setUsage(THREE.DynamicDrawUsage), meshes = L.meshes.map(m => { const g = new THREE.BufferGeometry(); g.setIndex(m.geometry.index); for (const k in m.geometry.attributes) g.setAttribute(k, k === 'aFade' ? one : m.geometry.attributes[k]); const o = new THREE.InstancedMesh(g, m.material, 1); o.instanceMatrix = im; o.count = 0; o.visible = false; o.frustumCulled = false; o.receiveShadow = m.receiveShadow; o.layers.set(3); o.name = p.name + '#mirror'; G.scene.add(o); return o; }); return { im, meshes, n: 0 }; }); this.list.push({ p, lods, was: [] }); }
    this.f = new THREE.Frustum(); this.P = new Float32Array(24);
  }
  begin(pm, c, k) {
    this.f.setFromProjectionMatrix(pm); this.f.planes.forEach((p, i) => { this.P[i * 4] = p.normal.x; this.P[i * 4 + 1] = p.normal.y; this.P[i * 4 + 2] = p.normal.z; this.P[i * 4 + 3] = p.constant; }); const P = this.P;
    for (const m of this.list) { const { p, lods } = m, S = p.sph, last = lods.length - 1, far = p.r[last] * (p.r[last] > 1e8 ? 1 : k * .9); for (const L of lods) L.n = 0;
      for (let i = 0; i < p.n; i++) { const j = i * 4, x = S[j], y = S[j + 1], z = S[j + 2], r = S[j + 3]; if (y + r < 0) continue; const d = Math.max(0, Math.hypot(x - c.x, y - c.y, z - c.z) - r); if (d > far || (p.tree && d > 55 && i & 1)) continue; let out = false; for (let q = 0; q < 24 && !out; q += 4) out = P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3] < -r; if (out) continue;
        let l = 0; while (l < last && d > p.r[l] * k * (p.tree ? .22 : .45)) l++; const L = lods[l]; L.im.array.set(p.mat.subarray(i * 16, i * 16 + 16), L.n++ * 16); }
      p.lods.forEach((L, i) => { for (const o of L.meshes) { o.userData.mv = o.visible; o.visible = false; } const Q = lods[i]; if (Q.n) { Q.im.clearUpdateRanges(); Q.im.addUpdateRange(0, Q.n * 16); Q.im.needsUpdate = true; } for (const o of Q.meshes) { o.count = Q.n; o.visible = Q.n > 0; } }); }
  }
  /** people and animals: only those near enough to be recognised in the water, and inside its view */
  actors(scene, c, now) {
    if (!this.act || now - this.actT > 2) { this.actT = now; this.act = []; scene.traverse(o => { if (o.isSkinnedMesh) this.act.push(o); }); } this.hid = []; for (const o of this.act) { if (!o.visible) continue; B0.min.setFromMatrixPosition((o.skeleton?.bones[0] ?? o).matrixWorld); SP.center.copy(B0.min); SP.radius = 1.7; if (SP.center.distanceTo(c) > 30 || !this.f.intersectsSphere(SP)) { o.visible = false; this.hid.push(o); } }
  }
  end() { for (const o of this.hid) o.visible = true; for (const { p, lods } of this.list) { for (const L of p.lods) for (const o of L.meshes) o.visible = o.userData.mv; for (const L of lods) for (const o of L.meshes) o.visible = false; } }
}

export class Water {
  constructor(G) {
    this.G = G; this.t0 = performance.now(); const W = G.world, n = W.N, F = W.field, S = W.S, y = W.water, r = G.renderer, gl = this.gl = r.getContext(), half = new Uint16Array(n * n); for (let i = 0; i < half.length; i++) half[i] = THREE.DataUtils.toHalfFloat(F[i * 4]); const ft = this.field = new THREE.DataTexture(half, n, n, THREE.RedFormat, THREE.HalfFloatType); ft.minFilter = ft.magFilter = THREE.LinearFilter; ft.unpackAlignment = 2; ft.needsUpdate = true;
    // the surface: only the squares that hold water
    const c = S / (n - 1), m = Math.floor((n - 1) / CELL), pos = [], idx = [], cells = this.cells = [], vid = new Map(), box = this.box = new THREE.Box3(), at = (i, j) => { const k = j * 4096 + i; if (!vid.has(k)) { vid.set(k, pos.length / 3); pos.push(i * CELL * c - S / 2, 0, j * CELL * c - S / 2); } return vid.get(k); };
    for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { let lo = 1e9; for (let b = 0; b <= CELL; b++) for (let a = 0; a <= CELL; a++) lo = Math.min(lo, F[((j * CELL + b) * n + i * CELL + a) * 4]); if (lo > y) continue; const a = at(i, j), b = at(i + 1, j), d = at(i, j + 1), e = at(i + 1, j + 1); idx.push(a, d, b, b, d, e); const x = i * CELL * c - S / 2, z = j * CELL * c - S / 2; cells.push([x, z]); box.expandByPoint(P0.set(x, y - .2, z)); box.expandByPoint(P0.set(x + CELL * c, y + .2, z + CELL * c)); }
    if (!cells.length) box.set(new THREE.Vector3(-1, y - .2, -1), new THREE.Vector3(1, y + .2, 1)); this.cs = CELL * c; const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx);
    this.rings = Array.from({ length: RINGS }, () => new THREE.Vector4(0, 0, -99, 0)); this.ri = 0; this.cam = new THREE.PerspectiveCamera(); this.cam.layers.set(0); this.cam.layers.enable(3); this.M = new THREE.Matrix4(); this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.crop = new THREE.Matrix4(); this.odd = 0; this.win = null; this.k = .42;
    this.rt = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); this.rs = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); this.copy = null; const ob = obstacleMap(W, box), share = Object.fromEntries(['uTime', 'uFogCol', 'uFogHi', 'uFogSun', 'uFogP', 'uSunDir', 'uSunCol', 'uSky', 'uSnow', 'uSnowing', 'uRain', 'uWind', 'uWindDir', 'uDeep', 'uNight', 'tSky', 'tOcc', 'uAreaC', 'tLA', 'tLB', 'uLampK', 'uFlick'].map(k => [k, U[k]]));
    const depth = this.depth = { tDep: { value: null }, uVP: { value: new THREE.Vector3(1, 1, 0) }, uCNF: { value: new THREE.Vector2(.1, 1000) } }, u = this.u = { ...share, ...depth, uVP: { value: new THREE.Vector3(1, 1, .001) }, tCol: { value: null }, tField: { value: ft }, uFS: { value: S }, uFN: { value: n }, tMir: { value: this.rt.texture }, tMirS: { value: this.rs.texture }, uMirM: { value: this.M }, uMirR: { value: new THREE.Vector4(0, 0, 1, 1) }, uPlanar: { value: 1 }, uHas: { value: 1 }, uRing: { value: this.rings }, uRN: { value: 0 }, tWave: { value: waveMap() }, tPeb: { value: pebbleMap() }, tObs: { value: ob.map }, uObsR: { value: ob.rect }, uVPm: { value: new THREE.Matrix4() }, uInvVP: { value: new THREE.Matrix4() } };
    const mat = new THREE.ShaderMaterial({ transparent: true, uniforms: u, vertexShader: 'varying vec3 P; void main(){ P = (modelMatrix*vec4(position,1.)).xyz; gl_Position = projectionMatrix*viewMatrix*vec4(P,1.); }', fragmentShader: FRAG });
    this.mesh = new THREE.Mesh(geo, mat); this.mesh.name = 'water'; this.mesh.position.y = y; this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; G.scene.add(this.mesh); this.mesh.onBeforeRender = (_, __, cam) => this.grab(cam);
    // occlusion probe: the mirror and the copy are only made while some of the water is really on screen (not merely behind houses or hills)
    const probe = this.probe = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, transparent: true, fog: false })); this.query = gl.createQuery(); this.pending = this.asking = false; this.seen = true;
    probe.position.y = y + .01; probe.renderOrder = 60; probe.layers.set(2); probe.frustumCulled = false; G.scene.add(probe);
    probe.onBeforeRender = () => { if (this.pending) return; gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, this.query); this.asking = true; }; probe.onAfterRender = () => { if (!this.asking) return; gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE); this.asking = false; this.pending = true; };
    const t0 = performance.now(); this.shore = buildShore(G); this.bakeMs = performance.now() - t0; this.mist = buildMist(G, depth); this.pools = new MirrorPools(G); G.events.on('splash', e => e?.pos && this.ring(e.pos.x, e.pos.z, Math.min(1.6, .7 + (e.size ?? .5)))); this.swim = 0; this.buildMs = performance.now() - this.t0;
  }
  show(v) { this.mesh.visible = this.probe.visible = v; for (const c of this.shore.chunks) c.snow.visible = v; }
  ring(x, z, s = 1) { this.rings[this.ri = (this.ri + 1) % RINGS].set(x, z, U.uTime.value, s); }
  setSize(w, h, k) { this.on = k > 0; this.k = k; this.full = [w, h]; this.rt.setSize(Math.max(16, Math.round(w * (k ? Math.min(.75, k * 1.5) : .02))), Math.max(16, Math.round(h * (k ? Math.min(.75, k * 1.5) : .02)))); this.rs.setSize(Math.ceil(this.rt.width / 3), Math.ceil(this.rt.height / 3)); this.u.uPlanar.value = this.on ? 1 : .6; this.last = null; }
  /** copies what has been drawn so far (all the solid things) into textures the water can read */
  grab(cam) {
    const r = this.G.renderer, rt = r.getRenderTarget(); if (!rt || !r.properties) return; const gl = this.gl, p = r.properties.get(rt), src = p.__webglMultisampledFramebuffer ?? p.__webglFramebuffer; if (!src) return; let c = this.copy;
    if (!c || c.width !== rt.width || c.height !== rt.height) { c?.depthTexture?.dispose(); c?.dispose(); c = this.copy = new THREE.WebGLRenderTarget(rt.width, rt.height, { type: rt.texture.type, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthTexture: new THREE.DepthTexture(rt.width, rt.height, rt.depthTexture?.type ?? THREE.UnsignedIntType) }); r.initRenderTarget(c); this.u.tCol.value = c.texture; this.depth.tDep.value = c.depthTexture; }
    this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); this.win = this.window(cam); const near = this.win && this.dist < 42; this.u.uHas.value = near ? 1 : 0; if (near && (this.seen || this.pending)) { const dst = r.properties.get(c).__webglFramebuffer, w = c.width, h = c.height, f = this.win ?? [-1, -1, 1, 1], X0 = Math.max(0, Math.floor((f[0] * .5 + .46) * w)), X1 = Math.min(w, Math.ceil((f[2] * .5 + .54) * w)), Y0 = Math.max(0, Math.floor((f[1] * .5 + .46) * h)), Y1 = Math.min(h, Math.ceil((f[3] * .5 + .58) * h)), sc = gl.isEnabled(gl.SCISSOR_TEST); if (sc) gl.disable(gl.SCISSOR_TEST); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, src); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, dst); gl.blitFramebuffer(X0, Y0, X1, Y1, X0, Y0, X1, Y1, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT, gl.NEAREST); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, src); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, src); if (sc) gl.enable(gl.SCISSOR_TEST); }
    const u = this.u; u.uVP.value.set(c.width, c.height, 2 / (cam.projectionMatrix.elements[5] * c.height)); this.depth.uCNF.value.set(cam.near, cam.far); u.uVPm.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); u.uInvVP.value.copy(u.uVPm.value).invert(); this.mist.mesh.material.uniforms.uVP.value.set(c.width, c.height, 1);
  }
  /** a third of the size, for rough water and for the paths of the lanterns */
  small(r, fw, fh) {
    const gl = this.gl, a = this.rt, b = this.rs; if (r.properties.get(b).__webglFramebuffer === undefined) r.initRenderTarget(b); const A = r.properties.get(a).__webglFramebuffer, B = r.properties.get(b).__webglFramebuffer; gl.disable(gl.SCISSOR_TEST); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, A); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, B); gl.blitFramebuffer(0, 0, Math.round(fw * a.width), Math.round(fh * a.height), 0, 0, Math.round(fw * b.width), Math.round(fh * b.height), gl.COLOR_BUFFER_BIT, gl.LINEAR); r.state.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindFramebuffer(gl.FRAMEBUFFER, null); r.resetState();
  }
  update(dt) {
    const p = this.G.player, t = U.uTime.value; if (p?.inWater) { const v = Math.hypot(p.vel?.x ?? 0, p.vel?.z ?? 0); this.swim -= dt * (v > .4 ? 1 : .35); if (this.swim <= 0) { this.swim = .42; this.ring(p.pos.x + (Math.random() - .5) * .25, p.pos.z + (Math.random() - .5) * .25, v > .4 ? .8 : .4); } }
    let live = 0; this.rings.forEach((r, i) => { if (t - r.z < 4) live = i + 1; }); this.u.uRN.value = live; const s = U.uSky.value, l = U.uSunCol.value; U.uDeep.value.setRGB(.034 * s.r + .003 * l.r, .056 * s.g + .005 * l.g, .062 * s.b + .005 * l.b); this.shore.update(this.G.camera.position); this.mist.update();
  }
  /** true when the camera jumped, so an old mirror image would show */
  cut(c) { const j = !this.last || this.last.p.distanceTo(c.position) > 1.2 || this.last.q.angleTo(c.quaternion) > .10; return j; }
  /** part of the screen (-1..1) that can show water; null when there is none */
  window(c) {
    const e = this.pm.elements, y = this.mesh.position.y, s = this.cs; let x0 = 9, x1 = -9, y0 = 9, y1 = -9, d = 1e9; const f = this.fr, B = B0;
    for (const [x, z] of this.cells) { B.min.set(x, y - .01, z); B.max.set(x + s, y + .01, z + s); if (!f.intersectsBox(B)) continue; d = Math.min(d, B.distanceToPoint(c.position)); for (let k = 0; k < 4; k++) { const a = x + (k & 1) * s, b = z + (k >> 1) * s, w = e[3] * a + e[7] * y + e[11] * b + e[15]; if (w < .3) { x0 = -1; x1 = 1; y0 = -1; continue; } const X = (e[0] * a + e[4] * y + e[8] * b + e[12]) / w, Y = (e[1] * a + e[5] * y + e[9] * b + e[13]) / w; if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y; if (Y > y1) y1 = Y; } }
    if (x1 < x0) return null; this.dist = d; return [Math.max(-1, x0), Math.max(-1, y0), Math.min(1, x1), Math.min(1, y1)];
  }
  /** draws the mirrored world into the reflection map when water is on screen */
  mirror(r, scene) {
    const c = this.G.camera, y = this.mesh.position.y; if (!this.on || c.position.y < y + .05) return; this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); if (!this.fr.intersectsBox(this.box)) { this.seen = true; this.last = null; return; }
    if (this.pending && this.gl.getQueryParameter(this.query, this.gl.QUERY_RESULT_AVAILABLE)) { this.seen = !!this.gl.getQueryParameter(this.query, this.gl.QUERY_RESULT); this.pending = false; } const cut = this.cut(c); if (!this.seen && !cut) return; const win = this.window(c); if (!win || this.dist > 170) return;
    const every = (this.dist > 45 ? 3 : 2) + (this.G.quality.name === 'high' ? 0 : 1); if (this.odd++ % every && !cut) return; (this.last ??= { p: new THREE.Vector3(), q: new THREE.Quaternion() }).p.copy(c.position); this.last.q.copy(c.quaternion);
    // the window, a little larger for the ripples and for the turn of the head until the next image; left and right change places in a mirror
    const x0 = Math.max(-1.12, -win[2] - .12), x1 = Math.min(1.12, -win[0] + .12), y0 = Math.max(-1.25, win[1] - .25), y1 = Math.min(1.08, win[3] + .10), [W, H] = this.full, area = (x1 - x0) * (y1 - y0) / 4, k = Math.min(this.k * .85 * Math.sqrt(1 / area), this.k * 1.4, this.rt.width / (W * (x1 - x0) / 2), this.rt.height / (H * (y1 - y0) / 2)), vw = Math.max(8, Math.min(this.rt.width, Math.round(W * k * (x1 - x0) / 2))), vh = Math.max(8, Math.min(this.rt.height, Math.round(H * k * (y1 - y0) / 2)));
    const v = this.cam; v.near = c.near; v.far = c.far; const p = P0.setFromMatrixPosition(c.matrixWorld), d = P1.set(0, 0, -1).transformDirection(c.matrixWorld), up = P2.set(0, 1, 0).transformDirection(c.matrixWorld); v.position.set(p.x, 2 * y - p.y, p.z); v.up.set(up.x, -up.y, up.z); v.lookAt(p.x + d.x, 2 * y - p.y - d.y, p.z + d.z); v.updateMatrixWorld();
    const sx = 2 / (x1 - x0), sy = 2 / (y1 - y0); v.projectionMatrix.copy(c.projectionMatrix).premultiply(this.crop.set(sx, 0, 0, -(x1 + x0) / 2 * sx, 0, sy, 0, -(y1 + y0) / 2 * sy, 0, 0, 1, 0, 0, 0, 0, 1)); this.pools.begin(this.pm.multiplyMatrices(v.projectionMatrix, v.matrixWorldInverse), c.position, this.G.quality.cull); this.pools.actors(scene, c.position, performance.now() / 1000);
    const fw = vw / this.rt.width, fh = vh / this.rt.height; this.M.set(.5 * fw, 0, 0, .5 * fw, 0, .5 * fh, 0, .5 * fh, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse); this.u.uMirR.value.set(1 / this.rt.width, 1 / this.rt.height, fw - 1 / this.rt.width, fh - 1 / this.rt.height); // oblique near plane: nothing under the water gets into the mirror
    PL.set(N0.set(0, 1, 0), -(y - .03)).applyMatrix4(v.matrixWorldInverse); const e = v.projectionMatrix.elements, C = V4.set(PL.normal.x, PL.normal.y, PL.normal.z, PL.constant); Q.set((Math.sign(C.x) + e[8]) / e[0], (Math.sign(C.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); C.multiplyScalar(2 / C.dot(Q)); e[2] = C.x; e[6] = C.y; e[10] = C.z + 1; e[14] = C.w; v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
    const au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; U.uMirror.value = 1; this.mesh.visible = false; this.rt.viewport.set(0, 0, vw, vh); this.rt.scissor.set(0, 0, vw, vh); this.rt.scissorTest = true; r.setRenderTarget(this.rt); r.render(scene, v); U.uMirror.value = 0; this.mesh.visible = true; this.pools.end(); this.small(r, fw, fh); r.shadowMap.autoUpdate = au;
  }
}
const P0 = new THREE.Vector3(), P1 = new THREE.Vector3(), P2 = new THREE.Vector3(), N0 = new THREE.Vector3(), PL = new THREE.Plane(), V4 = new THREE.Vector4(), Q = new THREE.Vector4(), B0 = new THREE.Box3(), SP = new THREE.Sphere();
