// The far world: the walls of the valley, two snowy ridges behind them and the big volcano in the north. The relief is computed once on the graphics chip (ridges, then gullies
// that run down the slope), read back for the meshes and kept as normal maps; one small shader lays rock strata, snow and aerial perspective on it. Banks of mist lie between the ridges.
import * as THREE from 'three';
import { U, NOISE, ATMO } from './materials.js';
export const VOLCANO = { x: 70, z: -1090, h: 600, r: 800 };
/** The valley has walls. Small world (640 m): they start 211 m from the middle, or where the ground climbs above HIGH. Large world: they follow the limit of the walk (layout.play), 16 m outside it.
 *  Beyond that line the wall is drawn here (same big shape as the level, finer relief) and the terrain mesh stops; collisions keep using the level. */
const HIGH = 40;
function plan(W) {
  const big = W.S > 700, play = big ? W.layout.play : null, edge = (x, z) => { if (!big) return 211; if (!play?.length) return W.S / 2 - 90; const a = (Math.atan2(x, -z) * 180 / Math.PI + 360) % 360; let i = 0; while (i < play.length - 1 && play[i + 1][0] <= a) i++; const [a0, r0] = play[i], [a1, r1] = play[(i + 1) % play.length], w = ((a1 - a0 + 360) % 360) || 360; return r0 + (r1 - r0) * Math.min(1, ((a - a0 + 360) % 360) / w) + 16; };
  /* radius of the crest, height, seed, half width ; map size and mesh size (around, across) */
  const ridges = big ? [{ wall: true, R: 435, H: 185, s: 1.7, w: 150, map: [3072, 384], net: [640, 58], far: 0 }, { R: 705, H: 250, s: 7.3, w: 160, map: [2560, 192], net: [360, 30], far: .5 }, { R: 980, H: 345, s: 13.1, w: 220, map: [2048, 160], net: [300, 24], far: 1 }]
    : [{ wall: true, R: 315, H: 150, s: 1.7, w: 137, map: [3072, 448], net: [560, 54], far: 0 }, { R: 590, H: 205, s: 7.3, w: 150, map: [2560, 192], net: [360, 30], far: .5 }, { R: 850, H: 285, s: 13.1, w: 210, map: [2048, 160], net: [300, 24], far: 1 }];
  return { big, edge, ridges, mist: big ? [[1150, 270, .92, 11, 1], [835, 175, .88, 5, 2], [588, 135, .80, 2, 3]] : [[1010, 210, .92, 11, 1], [715, 128, .88, 5, 2], [470, 96, .80, 2, 3]] };
}
const CONE = { cone: true, R: 0, H: VOLCANO.h, s: 3.1, w: VOLCANO.r, map: [1536, 384], net: [200, 60], far: .42 };

const FIELD = /* glsl */`
varying vec2 vUv; uniform vec4 uR; uniform vec2 uC; uniform float uCone, uWall; uniform vec3 uW; uniform sampler2D tF; const float PI2 = 6.2831853;
vec2 h22(vec2 p){ vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q += dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); return mix(mix(h22(i).x,h22(i+vec2(1,0)).x,f.x), mix(h22(i+vec2(0,1)).x,h22(i+vec2(1,1)).x,f.x), f.y); }
float rdg(vec2 p, int o){ float s=0., a=.5, w=1.; for(int i=0;i<o;i++){ float n = 1.-abs(vn(p)*2.-1.); n = n*n*w; s += n*a; w = min(1.,n*1.7); p = mat2(1.62,1.21,-1.21,1.62)*p+5.3; a *= .48; } return s; }
vec2 at(vec2 uv){ float a = uv.x*PI2; vec2 d = vec2(cos(a),sin(a)); return uCone > .5 ? uC+d*uv.y*uR.w : d*(uR.x+(uv.y*2.-1.)*uR.w); }
/** level under a point: height, metres outside the line where the wall starts (uW = samples, size, large world) */
vec2 level(vec2 p){ float r = length(p), R = min(r, uW.y*.5-44.); vec2 q = uW.z > .5 ? p*R/max(r,1.) : clamp(p,-uW.y*.5+.5,uW.y*.5-.5); vec2 t = texture2D(tF, q*(uW.x-1.)/uW.y/uW.x+.5).rg; return vec2(t.r, t.g+r-length(q)); }
/** the big shape: height in metres at a point of the world */
float base(vec2 p){
  if (uCone > .5) { vec2 q = p-uC; float d = length(q), k = d/uR.w, a = vn(q*.006+9.)-.5; k = clamp(k*(1.+a*.16),0.,1.); float c = .045; return uR.y*(k < c ? .965-.05*(1.-k/c)+.02*vn(q*.05) : pow(max(0.,1.-(k-c)/(1.-c)),2.25)*.98); }
  if (uWall > .5) { float r = length(p), a = atan(p.y,p.x), n = vn(vec2(cos(a),sin(a))*3.1+4.)*.65+vn(vec2(cos(a),sin(a))*7.3+1.)*.35; vec2 l = level(p); float h = l.x;
    if (uW.z > .5) return (h+(rdg(p*.0125+3.,4)-.40)*1.25*max(h-56.,0.)*smoothstep(12.,60.,l.y))*mix(1.,mix(.80,1.22,smoothstep(.30,.72,n)),smoothstep(35.,85.,l.y))*(1.-smoothstep(495.,585.,r)); h *= mix(1., mix(.52,1.22,smoothstep(.30,.72,n)), smoothstep(262.,318.,r)); { vec2 c = p*.0105+vec2(vn(p*.017+2.),vn(p*.017+8.))*.55; h += (rdg(c+7.,5)-.42)*62.*smoothstep(4.,75.,l.y)*smoothstep(20.,75.,h); } return h*(1.-.9*smoothstep(330.,450.,r)); }
  float r = length(p), k = abs(r-uR.x)/uR.w, a = atan(p.y,p.x), north = exp(-pow((a+1.51)/.62,2.)); vec2 q = p/uR.w; q += (vec2(vn(q*1.3+3.),vn(q*1.3+17.))-.5)*.55; k += (vn(q*1.6+uR.z)-.5)*.55*smoothstep(1.,.6,k);
  float prof = pow(clamp(1.-k,0.,1.),1.15), m = rdg(q*.92+uR.z,5), big = vn(q*.55+uR.z*2.); return uR.y*prof*(.30+1.05*m+.42*big)*(1.-.62*north); }
/** gullies cut along the slope: x height, yz slope of the furrows */
vec3 furrow(vec2 p, vec2 dir){ vec2 ip = floor(p), fp = fract(p); vec3 va = vec3(0.); float wt = 0.; for(int i=-2;i<=1;i++) for(int j=-2;j<=1;j++){ vec2 o = vec2(i,j), pp = fp+o-h22(ip-o)*.5; float w = exp(-dot(pp,pp)*2.), mag = dot(pp,dir); wt += w; va += vec3(cos(mag*PI2), -sin(mag*PI2)*dir)*w; } return va/wt; }
`;
const HEIGHT = /* glsl */`${FIELD}
void main(){ vec2 p = at(vUv); float e = uWall > .5 ? 9. : 3., h = base(p); vec2 g = vec2(base(p+vec2(e,0.))-h, base(p+vec2(0.,e))-h)/e; float sl = length(g), am = smoothstep(.05,.75,sl)*smoothstep(0.,.12,h/uR.y); vec2 dir = g.yx*vec2(1.,-1.)*(uCone > .5 ? 1.5 : uWall > .5 ? 1.1 : 1.35);
  vec3 er = vec3(0.); float a = .52, f = uCone > .5 ? .0055 : uWall > .5 ? .021 : 1.75/uR.w; vec3 s; for(int i=0;i<5;i++){ s = furrow(p*f, dir+er.zy*vec2(1.,-1.)*.9); er += s*a*vec3(1.,1.4,1.4); a *= .47; f *= 2.05; }
  float cut = er.x*am, y = h + cut*uR.y*(uCone > .5 ? .014*(.4+1.2*vn(p*.004)) : .115); if (uWall > .5) { float q = level(p).y, k = smoothstep(-8.,26.,q), m = uW.z > .5 ? smoothstep(0.,16.,q) : smoothstep(${HIGH - 5}.,${HIGH + 3}.,h); y = h + cut*13.*k*m + mix(-.6*(1.-smoothstep(-4.,0.,q))-uW.z*6.*(1.-smoothstep(-14.,-4.,q)), .45+1.0*smoothstep(${HIGH}.,60.,h), m) + 16.; } gl_FragColor = vec4(-16.+y, cut, 0., 1.); }`;
/** normal (xz), how hollow the place is, how much sky it sees */
const NORMAL = /* glsl */`${FIELD} uniform sampler2D tH; uniform vec2 uPx;
void main(){ vec2 e = uPx; vec2 a0 = vec2(fract(vUv.x-e.x),vUv.y), a1 = vec2(fract(vUv.x+e.x),vUv.y), b0 = vec2(vUv.x,max(vUv.y-e.y,e.y*.5)), b1 = vec2(vUv.x,min(vUv.y+e.y,1.-e.y*.5)); vec2 p0 = at(a0), p1 = at(a1), q0 = at(b0), q1 = at(b1); vec4 h0 = texture2D(tH,a0), h1 = texture2D(tH,a1), k0 = texture2D(tH,b0), k1 = texture2D(tH,b1);
  vec3 u = vec3(p1.x-p0.x, h1.r-h0.r, p1.y-p0.y), v = vec3(q1.x-q0.x, k1.r-k0.r, q1.y-q0.y), n = normalize(cross(u,v)); if (n.y < 0.) n = -n; float h = texture2D(tH,vUv).r, c = 0., w = 0.; for(int i=1;i<=6;i++) for(int j=0;j<8;j++){ float an = float(j)*.785+float(i); vec2 o = vec2(cos(an),sin(an))*float(i*i)*.9; float t = texture2D(tH, vec2(fract(vUv.x+o.x*e.x), clamp(vUv.y+o.y*e.y,.002,.998))).r; c += (t-h)/float(i*i+2); w += 1.; }
  c /= w; gl_FragColor = vec4(n.xz*.5+.5, clamp(.5+c*1.1,0.,1.), clamp(1.-max(c,0.)*1.3,0.,1.)); }`;

const VERT = 'varying vec3 P; varying vec2 vU; void main(){ P = (modelMatrix*vec4(position,1.)).xyz; vU = uv; gl_Position = projectionMatrix*viewMatrix*vec4(P,1.); }';
const ROCK = /* glsl */`
varying vec3 P; varying vec2 vU; uniform sampler2D tN; uniform vec3 uSunCol, uSky, uGnd; uniform vec4 uR; uniform vec2 uC; uniform float uCone, uFar, uNight, uSnow, uTime, uBase; ${NOISE}${ATMO}
// noise laid on the wall seen from the east and from the south, blended by the way the slope faces
#define WALL(fx,fy,o) mix(vnoise(vec2(P.x*(fx),(fy))+o), vnoise(vec2(P.z*(fx),(fy))+o+3.7), tw)
void main(){ vec4 t = texture2D(tN,vU); vec3 n; n.xz = t.xy*2.-1.; n.y = sqrt(max(.02,1.-dot(n.xz,n.xz))); vec4 tm = texture2D(tN,vU,2.4); vec3 nm; nm.xz = tm.xy*2.-1.; nm.y = sqrt(max(.02,1.-dot(nm.xz,nm.xz))); n = normalize(mix(n,nm,.45)); float slope = mix(1.-n.y,1.-nm.y,.45), hf = P.y/uR.y, D = length(P-cameraPosition), tw = smoothstep(.3,.7,abs(n.x)/(abs(n.x)+abs(n.z)+1e-3));
  float w1 = vnoise(P.xz*.021+P.y*.013), w2 = WALL(.045,P.y*.05,0.), fine = WALL(.16,P.y*.42+w1*4.,0.)*.6+WALL(.45,P.y*1.1,5.)*.4, cl = smoothstep(110.,30.,D); if (cl > 0.) { float m = WALL(1.3,P.y*1.5,2.)*.55+WALL(3.7,P.y*4.1,8.)*.3+WALL(9.,P.y*9.,1.)*.15; fine = mix(fine, fine*.55+m*.45, cl); n = normalize(n+vec3((m-.5)*.5,0.,(fine-.5)*.5)*cl*.8); }
  // strata: thin tilted beds, broken by joints; each ledge holds a line of snow
  float bed = P.y*.34+P.x*.050-P.z*.036+w1*2.2, b0 = vnoise(vec2(bed*.42,w2*1.2+3.)), b1 = vnoise(vec2(bed*1.9,w2*5.+7.)), joint = WALL(.33,P.y*.055+w1*2.,11.), runs = WALL(.115,P.y*.016+w1*1.5,21.)*.6+WALL(.31,P.y*.030,31.)*.4, ledge = smoothstep(.60,.82,b1*.7+fine*.3);
  vec3 rock = mix(vec3(.040,.052,.078), vec3(.128,.138,.166), b0*.45+fine*.35+joint*.2); rock = mix(rock, vec3(.135,.122,.122), smoothstep(.60,.9,b0)*.40); rock *= .62+.42*b1+.34*joint; rock *= mix(1., .35+1.3*smoothstep(.25,.75,fine), cl*.85);
  float hollow = mix(t.b,tm.b,.6)-.5, aspect = dot(nm.xz, vec2(-.55,-.83)), sn; if (uCone > .5) { float an = atan(P.z-uC.y,P.x-uC.x), rib = vnoise(vec2(an*17.,hf*1.3))*.55+vnoise(vec2(an*43.,hf*3.+5.))*.30+vnoise(vec2(an*101.,hf*7.+9.))*.15; sn = smoothstep(-.05,.07, hf-.40+(rib-.5)*.62+hollow*.6+aspect*.05); sn *= 1.-.55*smoothstep(.62,.80,rib)*smoothstep(.99,.7,hf); rock = mix(vec3(.050,.075,.125), rock, .45)*(.8+.5*rib); }
  else sn = smoothstep(-.09,.12, .59-slope*1.06+clamp(hollow,-.2,.2)*1.25+(runs-.5)*.34+(fine-.5)*.20+(ledge-.35)*.13+(w1-.5)*.20+aspect*.24+(hf-.4)*.26+(uSnow-.5)*.12);
  vec3 snow = vec3(.80,.855,.93)*(.92+.08*w1+.05*fine); // firs on the lower slopes, in tongues that climb the ribs
  float tree = (1.-uCone)*smoothstep(.10,-.10, (P.y-uBase)/(62.+38.*w1)-.80+hollow*.8+(w2-.5)*.5+(WALL(.42,P.y*.07,13.)-.5)*.55+(WALL(1.1,P.y*.16,17.)-.5)*.35)*smoothstep(.90,.66,slope)*smoothstep(45.,130.,D), tip = WALL(.95,P.y*.42,0.)*.55+WALL(2.1,P.y*1.0,6.)*.45; vec3 fir = mix(vec3(.034,.052,.068), vec3(.44,.51,.61), smoothstep(.42,.74,tip)*.60);
  vec3 c = mix(rock, snow, sn); c = mix(c, fir, tree); float s2 = max(sn*(1.-tree), tree*.3); n = normalize(n+vec3((joint-.5)*.5,(ledge-.4)*.25,(joint-.5)*.5)*(1.-sn)*(1.-uCone));
  // light: the low sun rakes the relief, hollows stay blue
  float nl = dot(n,uSunDir), lit = smoothstep(-.02,.42,nl)*.85+.15*max(nl,0.); lit *= mix(1.,.35,smoothstep(.10,.35,hollow)*(1.-max(nl,0.))); vec3 amb = mix(uGnd,uSky,n.y*.5+.5)*(.55+.45*t.a); c *= amb*mix(vec3(1.),vec3(.86,.97,1.13),s2)*.98 + uSunCol*lit*.34;
  vec3 V = P-cameraPosition; float L = D; V /= L; vec4 f = fogAt(cameraPosition+V*min(L, 170.+(L-170.)*.26)); float veil = mix(.70,1.02,uFar); f.a = 1.-pow(1.-f.a,veil); f.a = max(f.a, mix(.11+.05*(1.-hf),.44,uFar)*(1.-.35*uNight)); f.rgb = mix(f.rgb, uFogHi, .30*(1.-smoothstep(.0,.5,f.a)));
  float low = smoothstep(mix(46.,120.,uFar),-8.,P.y-uBase+(w1-.5)*24.); f.a = mix(f.a, 1., low*mix(.30,.62,uFar)); { float a = atan(P.z,P.x)*uR.x*.011, bk = vnoise(vec2(a+uTime*.004,P.y*.030))*.6+vnoise(vec2(a*2.7-uTime*.006,P.y*.07+4.))*.4; float top = mix(58.,120.,uFar), band = smoothstep(top,top*.2,P.y-uBase+(bk-.5)*70.)*smoothstep(.34,.72,bk+.12)*(1.-uCone); f.a = mix(f.a, 1., band*mix(.62,.75,uFar)*smoothstep(60.,170.,D)); f.rgb = mix(f.rgb, uFogCol*1.03+uSunCol*.03, band*.7); } gl_FragColor = vec4(mix(c, f.rgb, f.a), 1.); }`;
const MIST = /* glsl */`
varying vec3 P; varying vec2 vU; uniform vec3 uSunCol, uSky; uniform float uTime, uK, uTop, uSeed, uNight; ${NOISE}${ATMO}
void main(){ float a = atan(P.z,P.x), r = length(P.xz); vec2 q = vec2(a*r*.0052+uSeed+uTime*.0012, P.y*.016); float n = vnoise(q)*.55+vnoise(q*2.3+vec2(uTime*.002,3.))*.28+vnoise(q*5.1+9.)*.17, h = (P.y+14.)/(uTop+14.);
  float body = smoothstep(1.,.12, h+(n-.5)*1.05)*smoothstep(-.02,.10,h), lip = smoothstep(.25,.75,body)*(1.-smoothstep(.75,1.,body)); vec3 V = normalize(P-cameraPosition); float mu = max(dot(V,uSunDir),0.);
  vec3 c = mix(uFogCol, uFogHi, .25*h) + uSunCol*(.018+.07*lip+.10*pow(mu,5.))*(1.-.45*uNight) + uSky*.10*lip + uFogSun*pow(mu,6.)*.6; float al = body*uK; if (al < .004) discard; gl_FragColor = vec4(c, al); }`;

export function backdrop(G) {
  const r = G.renderer, W = G.world, { big, edge, ridges, mist: banks } = plan(W), group = new THREE.Group(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; const keep = r.getRenderTarget(), auto = r.autoClear; r.autoClear = false;
  const draw = (frag, uniforms, target) => { const m = quad.material = new THREE.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy,0.,1.); }', fragmentShader: frag }); r.setRenderTarget(target); r.render(quad, cam); m.dispose(); };
  const share = Object.fromEntries(['uFogCol', 'uFogHi', 'uFogSun', 'uFogP', 'uSunDir', 'uSunCol', 'uSky', 'uGnd', 'uNight', 'uSnow', 'uTime'].map(k => [k, U[k]]));
  const mountain = d => {
    const [mw, mh] = d.map, [nu, nv] = d.net, u = { uR: { value: new THREE.Vector4(d.R, d.H, d.s, d.w) }, uC: { value: new THREE.Vector2(VOLCANO.x, VOLCANO.z) }, uCone: { value: d.cone ? 1 : 0 }, uWall: { value: d.wall ? 1 : 0 }, tF: { value: field }, uW: { value: new THREE.Vector3(W.N, W.S, big ? 1 : 0) }, uBase: { value: big && !d.cone ? 48 : 0 } };
    const hi = new THREE.WebGLRenderTarget(mw, mh, { type: THREE.FloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); draw(HEIGHT, u, hi); const H = new Float32Array(mw * mh * 4); r.readRenderTargetPixels(hi, 0, 0, mw, mh, H);
    const no = new THREE.WebGLRenderTarget(mw, mh, { type: THREE.UnsignedByteType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, anisotropy: 8 }); draw(NORMAL, { ...u, tH: { value: hi.texture }, uPx: { value: new THREE.Vector2(1 / mw, 1 / mh) } }, no); hi.dispose();
    const pos = new Float32Array((nu + 1) * (nv + 1) * 3), uv = new Float32Array((nu + 1) * (nv + 1) * 2), ix = []; let k = 0, q = 0;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const s = i / nu, t = d.cone ? Math.pow(j / nv, 1.35) : j / nv, a = s * Math.PI * 2, c = Math.cos(a), z = Math.sin(a), rad = d.cone ? t * d.w : d.R + (t * 2 - 1) * d.w, X = Math.min(mw - 1, Math.floor((s % 1) * mw)), Y = Math.min(mh - 1, Math.floor(t * mh)), h = H[(Y * mw + X) * 4]; pos[k++] = (d.cone ? VOLCANO.x : 0) + c * rad; pos[k++] = h; pos[k++] = (d.cone ? VOLCANO.z : 0) + z * rad; uv[q++] = s; uv[q++] = t; }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + nu + 1; if (d.wall && big && [a, a + 1, b, b + 1].every(v => { const x = pos[v * 3], z = pos[v * 3 + 2]; return Math.hypot(x, z) < edge(x, z) - 8; })) continue; ix.push(a, a + 1, b, a + 1, b + 1, b); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(ix);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...share, ...u, tN: { value: no.texture }, uFar: { value: d.far } }, vertexShader: VERT, fragmentShader: ROCK })); m.renderOrder = 800; group.add(m);
  };
  const hf = new Uint16Array(W.N * W.N * 2), half = THREE.DataUtils.toHalfFloat, st = W.S / (W.N - 1); for (let j = 0, i = 0; j < W.N; j++) for (let k = 0; k < W.N; k++, i++) { const x = k * st - W.S / 2, z = j * st - W.S / 2; hf[i * 2] = half(W.field[i * 4]); hf[i * 2 + 1] = half(Math.hypot(x, z) - edge(x, z)); }
  const field = new THREE.DataTexture(hf, W.N, W.N, THREE.RGFormat, THREE.HalfFloatType); field.minFilter = field.magFilter = THREE.LinearFilter; field.needsUpdate = true;
  ridges.forEach(mountain); mountain(CONE); r.setRenderTarget(keep); r.autoClear = auto; quad.geometry.dispose(); field.dispose();
  // the terrain ends where the walls begin: fewer triangles, and the mountains no longer throw the whole valley into shadow when the sun is low. Its meshes are built on the way (core/terrain.js), so each new one is cut once, when it shows up
  const done = new WeakSet(), trim = m => { const g = m?.geometry; if (!g || done.has(g)) return; done.add(g); const p = g.attributes.position, ix = g.index?.array; if (!p || !ix) return; const n = p.count, stay = new Uint8Array(n), out = []; let all = true;
    for (let v = 0; v < n; v++) { const x = p.getX(v), z = p.getZ(v), d = Math.hypot(x, z), e = edge(x, z); if (d < e + (big ? 3 : 0) && (big || d < 182 || p.getY(v) < HIGH + 6)) stay[v] = 1; else all = false; } if (all) return;
    for (let i = 0; i < ix.length; i += 3) if (stay[ix[i]] || stay[ix[i + 1]] || stay[ix[i + 2]]) out.push(ix[i], ix[i + 1], ix[i + 2]); if (out.length < ix.length) g.setIndex(new THREE.BufferAttribute(new Uint16Array(out), 1)); };
  const cut = () => { if (W.terrain) for (const m of W.terrain.children) trim(m); for (const c of W.chunks) trim(c.mesh); }, up = W.updateTerrain; if (up) W.updateTerrain = (...a) => { up(...a); cut(); }; cut();
  // sea of cloud: soft banks at the foot of each ridge, drifting very slowly
  const mist = (R, top, k, seed, order) => { const g = new THREE.CylinderGeometry(R, R, top + 14, 72, 1, true); g.translate(0, (top - 14) / 2, 0); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, uniforms: { ...share, uK: { value: k }, uTop: { value: top }, uSeed: { value: seed } }, vertexShader: VERT, fragmentShader: MIST })); m.renderOrder = order; group.add(m); return m; };
  group.userData.mist = banks.map(b => mist(...b));
  group.traverse(o => { if (o.isMesh) { o.frustumCulled = false; o.updateMatrixWorld(); } }); G.scene.add(group); return group;
}
