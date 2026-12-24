// The surfaces of the game: glTF materials (or stand-ins) -> one Lambert-based shader with our own light model.
// Snow dusting, sky shelter, rooms, lamp field, wind, underwater tint, fog, dithered LOD fade: everything a surface needs to know about the world is here.
import * as THREE from 'three';

import { GUST, RIPPLES } from './rain.js';                 // rain.js imports nothing of the game: no circle
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), C3 = (r, g, b) => new THREE.Color().setRGB(r, g, b), v = value => ({ value });
/** uniforms shared by every material, written by the render system */
export const U = {
  uTime: v(0), uPlayer: v(V3(0, -99, 0)), uSunDir: v(V3(.4, .7, .3)), uWind: v(1), uWindDir: v(new THREE.Vector2(.8, .6)), uSnow: v(.5), uSnowing: v(0), uBody: v(0), uNight: v(0), uWet: v(.5),
  uSunCol: v(C3(1, 1, 1)), uSky: v(C3(.5, .6, .8)), uGnd: v(C3(.3, .35, .4)), uFogCol: v(C3(.6, .7, .8)), uFogHi: v(C3(.5, .6, .8)), uFogSun: v(C3(0, 0, 0)), uFogP: v(new THREE.Vector4(.002, .001, 16, .96)), uRoomAmb: v(C3(.3, .2, .12)),
  uLampK: v(new THREE.Vector2(1, 1)), uFlick: v(1), uRain: v(0), uRainWet: v(0), uPud: v(0), uBodyWet: v(0), uSteps: v(Array.from({ length: 4 }, () => new THREE.Vector4(0, 0, -99, 0))), uFocus: v(new THREE.Vector4(0, 0, 0, 0)), uWater: v(0), uDeep: v(C3(.02, .05, .09)), uMirror: v(0), uDim: v(0), tDet: v(null), tGround: v(null), uGroundN: v(new THREE.Vector2(2, 640)), uAreaC: v(new THREE.Vector2(0, 0)),
  tLA: v(null), tLB: v(null), tRoom: v(null), tOcc: v(null), tSky: v(null), tTrail: v(null), uTrail: v(new THREE.Vector4(0, 0, 1 / 72, 0)),
};
export const AREA = 448;                      // metres covered by the top-down maps (lamps, rooms, shelter), centred on U.uAreaC, which follows the hero (window.js)
const blank = (r, g, b, a) => { const t = new THREE.DataTexture(new Float32Array([r, g, b, a]), 1, 1, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; };
U.tLA.value = blank(0, 0, 0, 0); U.tLB.value = blank(0, 0, 0, 0); U.tRoom.value = blank(-9, 999, -999, 0); U.tOcc.value = blank(-99, -99, -99, 0); U.tSky.value = blank(.5, .6, .8, 1); U.tTrail.value = blank(0, 0, 0, 0); U.tGround.value = blank(-99, 9, 0, 0);
{ const t = new THREE.DataArrayTexture(new Uint8Array(32).fill(128), 1, 1, 8); t.needsUpdate = true; U.tDet.value = t; }

// ---- shared textures ------------------------------------------------------------------------------------------------------------------------
const PAL = { wood_dark: '3b2c24', wood_red: 'b02a1e', wood_light: '93734f', wood_floor: '6b4c35', plaster_white: 'd9d4c8', plaster_ochre: 'b08a5c', tile_roof: '2e3743', thatch: '7c6748', shoji: 'efe4c8', tatami: 'b5a56e', stone_block: '7d838b', stone_paving: '6f757e', rock_a: '5d636c', metal_dark: '2b2d31', metal_gold: 'c79a3e', fabric_red: 'a3231d', fabric_indigo: '26334f', fabric_kotatsu: '8c2226', straw: 'b89a5e', snow_cap: 'e6edf5', bark_a: '4a3d35', stone_dressed: '828990', cloth_canvas: 'bfb298', paper_washi: 'efe7d6', ceramic_glaze: 'cbd0c5', bamboo_culm: '7d7f52', moss: '4b5433', ice: 'c4dcec', leaf_standin: '31493f' };
const GLOW = { glow_paper: 'ff9440', glow_red: 'ff4a22', glow_fire: 'ff8a30' };
const ROUGH = { metal_dark: .45, metal_gold: .32, wood_floor: .5, tile_roof: .55, stone_paving: .6, wood_red: .62, snow_cap: .9, ceramic_glaze: .2, ice: .12 };
// close range layer [index in detail.webp, tiles per texture tile, strength] ; foot = [damp band, moss, frost, polish of trodden wood]
const DET = { wood_dark: [0, 6.5, .7], wood_red: [0, 6.5, .45], wood_light: [0, 6.5, .8], wood_floor: [0, 6.5, .6], plaster_white: [3, 10, .42], plaster_ochre: [3, 10, .5], tile_roof: [1, 9, .3], thatch: [4, 5, .8], shoji: [3, 5, .3], paper_washi: [3, 5, .35], tatami: [4, 9, .5], stone_block: [1, 7, .45], stone_dressed: [1, 7, .5], stone_paving: [1, 10, .5], rock_a: [1, 11, .7], metal_dark: [7, 5, .8], metal_gold: [7, 4, .5], metal_steel: [7, 4, .5], fabric_red: [2, 8, .8], fabric_indigo: [2, 8, .8], fabric_kotatsu: [2, 8, .6], cloth_canvas: [2, 8, .7], straw: [4, 3, .7], bark_a: [0, 5, .7], snow_cap: [5, 11, .8], bamboo_culm: [0, 3, .4], moss: [1, 5, .5], ceramic_glaze: [3, 3, .15] };
const FOOT = n => /^wood_red/.test(n) ? [.6, 0, .30, .2] : /^wood/.test(n) ? [1, .25, .55, 1] : /^plaster/.test(n) ? [1, .25, .15, 0] : /^(stone|rock)/.test(n) ? [.7, 1, .2, 0] : /^bark/.test(n) ? [.4, .8, .4, 0] : /^(tile|thatch|straw|bamboo)/.test(n) ? [.3, .2, .3, 0] : /^metal/.test(n) ? [0, 0, .25, 0] : [0, 0, 0, 0];
const TWO = { rock_a: 2, plaster_white: 1, plaster_ochre: 1, stone_dressed: 1, bark_a: 1 };        // 1: colour, 2: colour and relief read again at another scale, so that no repeat shows
const BASE = import.meta.env.BASE_URL, bank = new Map(), waiting = [];
let maxSize = 2048, aniso = 8;
export const setTextureLimits = (s, a) => { maxSize = s; aniso = a; };
async function image(file, size) {
  try { const r = await fetch(`${BASE}textures/${file}.webp`); if (!r.ok || !/image/.test(r.headers.get('content-type') || 'image')) return null; const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), s = size ?? Math.min(maxSize, b.width); if (b.width === s && b.height === s) return b; const c = await createImageBitmap(b, { resizeWidth: s, resizeHeight: s, resizeQuality: 'high' }); b.close(); return c; } catch { return null; }
}
const texture = (img, srgb) => { if (!img) return null; const t = new THREE.Texture(img); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
const shared = name => { if (!bank.has(name)) bank.set(name, Promise.all(['col', 'nrm', 'orm'].map(k => image(`${name}_${k}`))).then(([c, n, o]) => ({ map: texture(c, true), normalMap: texture(n), orm: texture(o) }))); return bank.get(name); };
/** 8 fine layers for the close range, one array texture (R G normal, B tone) */
let detAsked = false; async function detailTexture() { if (detAsked) return; detAsked = true; try { const r = await fetch(`${BASE}textures/detail.webp`); if (!r.ok || !/image/.test(r.headers.get('content-type') || 'image')) return; const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), n = b.width, L = b.height / n | 0, c = new OffscreenCanvas(n, n * L), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(b, 0, 0); b.close();
  const t = new THREE.DataArrayTexture(new Uint8Array(x.getImageData(0, 0, n, n * L).data.buffer), n, n, L); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(4, aniso); t.needsUpdate = true; U.tDet.value.dispose(); U.tDet.value = t; } catch { /* the surfaces simply stay smoother */ } }
/** resolves when every texture asked for so far is on its material */
export const texturesReady = () => Promise.all(waiting);

// terrain: one array texture for colours, one for normals (rgb = normal xy + roughness)
const LAYERS = ['ground_snow', 'ground_path', 'ground_dirt', 'rock_a', 'stone_paving'], LPAL = ['e3ebf4', '8d959f', '4d443d', '5d636c', '6f757e'];
const ARR = 1024, tGC = v(null), tGN = v(null);
{ const flat = (hex, srgb) => { const a = new Uint8Array(hex.length * 4); hex.forEach((h, i) => a.set([...[0, 2, 4].map(k => parseInt(h.slice(k, k + 2), 16)), 255], i * 4)); const t = new THREE.DataArrayTexture(a, 1, 1, hex.length); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; }; tGC.value = flat(LPAL, true); tGN.value = flat(['8080dc', '808099', '8080dc', '8080cc', '808090'], false); }
async function groundTextures() {
  const col = await Promise.all(LAYERS.map(n => image(n + '_col', ARR))), nrm = await Promise.all(LAYERS.map(n => image(n + '_nrm', ARR))), orm = await Promise.all(LAYERS.map(n => image(n + '_orm', ARR))); if (!col.some(Boolean)) return false;
  const c = new OffscreenCanvas(ARR, ARR), x = c.getContext('2d', { willReadFrequently: true }), A = new Uint8Array(ARR * ARR * 4 * LAYERS.length), B = new Uint8Array(ARR * ARR * 4 * LAYERS.length), get = (im, fb) => { x.fillStyle = fb; x.fillRect(0, 0, ARR, ARR); if (im) x.drawImage(im, 0, 0); return x.getImageData(0, 0, ARR, ARR).data; };
  LAYERS.forEach((_, i) => { const o = i * ARR * ARR * 4; const a = get(col[i], '#' + LPAL[i]).slice(); const r = get(orm[i], '#ffdc00').slice(), n = get(nrm[i], '#8080ff'); for (let k = 0; k < n.length; k += 4) { a[k + 3] = orm[i] ? r[k + 2] : 128; B[o + k] = n[k]; B[o + k + 1] = n[k + 1]; B[o + k + 2] = r[k + 1]; B[o + k + 3] = r[k]; } A.set(a, o); });      // alpha of the colour = relief, for the height blend
  for (const [u, a, s] of [[tGC, A, true], [tGN, B, false]]) { const t = new THREE.DataArrayTexture(a, ARR, ARR, LAYERS.length); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (s) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; u.value = t; } return true;
}

// ---- shared GLSL ----------------------------------------------------------------------------------------------------------------------------
export const NOISE = /* glsl */`
float h21(vec2 p){ p = fract(p*vec2(123.34, 345.45)); p += dot(p, p+34.345); return fract(p.x*p.y); }
float vnoise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }
float ign2(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056,.00583715)))); }
`;
/** fog, sky lookup, lamp field: usable in any fragment (or vertex) shader that gets the uniforms U */
export const ATMO = /* glsl */`
uniform vec3 uFogCol, uFogHi, uFogSun, uSunDir; uniform vec4 uFogP;
vec4 fogAt(vec3 P){ vec3 V = P-cameraPosition; float L = length(V); V /= max(L,1e-3); float H = uFogP.z, dy = V.y*L/H, D = uFogP.x*exp(-max(cameraPosition.y,0.)/H);
  float o = (abs(dy) < .01 ? 1. : (1.-exp(-clamp(dy,-6.,30.)))/dy)*D + uFogP.y; float l = max(0., L-5.); float f = (1.-exp(-o*l))*uFogP.w;
  vec3 c = mix(uFogCol, uFogHi, smoothstep(.02,.45,V.y)) + uFogSun*pow(max(dot(V,uSunDir),0.), 7.); return vec4(c, f); }
vec2 skyUV(vec3 d){ d.y = max(d.y,-.05); return d.xz/(1.+d.y)*.45+.5; }
`;
export const LAMPS = /* glsl */`
uniform sampler2D tLA, tLB; uniform vec2 uLampK; uniform float uFlick;
/** light of the lamps at P. L: direction, room: 1 inside a room */
uniform vec2 uAreaC;
vec3 lampAt(vec3 P, float room, out vec3 L, out float near){ L = vec3(0.,1.,0.); near = 0.; vec2 u = (P.xz-uAreaC)/${AREA}.+.5; if (any(lessThan(u,vec2(.002)))||any(greaterThan(u,vec2(.998)))) return vec3(0.); u.y = u.y*.5 + (room > .5 ? .5 : 0.);
  vec4 A = texture2D(tLA,u); if (A.z < 2e-4) return vec3(0.); vec4 B = texture2D(tLB,u); vec2 o = A.xy/A.z; float h = A.w/A.z - P.y, r2 = dot(o,o), d2 = r2+h*h; L = vec3(o.x,h,o.y)/sqrt(d2+.30);
  float att = (r2+3.5)/(3.5*(d2+1.05))*smoothstep(9.,3.,abs(h)); near = A.z; return B.rgb*att*mix(1.,uFlick,clamp(B.a/A.z,0.,1.))*(room > .5 ? uLampK.y : uLampK.x); }
`;
const FRAG = /* glsl */`
uniform float uTime, uWind, uSnow, uSnowing, uBody, uNight, uWet, uWater, uMirror; uniform vec3 uPlayer, uSunCol, uSky, uGnd, uRoomAmb, uDeep; uniform vec4 uFocus;
uniform sampler2D tRoom, tOcc, tSky, tGround; uniform vec2 uGroundN; uniform highp sampler2DArray tDet; uniform float uRough, uMet, uDim; uniform vec3 uDet; uniform vec4 uFoot; varying vec3 vWPos, vWN; varying float vFade; varying float vRnd;
${NOISE}${ATMO}${LAMPS}${RIPPLES}
uniform float uRain, uRainWet, uPud, uBodyWet; uniform vec4 uSteps[4]; float gPud = 0.;
float gWrap = 0., gRough = .85, gSpec = .04, gSnow = 0., gBack = 0., gSun = 1., gRoom = 0., gVis = 1., gH = .5, gWet = 0.; vec3 gT = vec3(0.,1.,0.);
/** height of the ground, signed distance to the middle of the street (m), weight of that, path */
vec4 groundAt(vec2 p){ vec2 u = clamp(p/uGroundN.y+.5,0.,1.); return texture2D(tGround,(u*(uGroundN.x-1.)+.5)/uGroundN.x); }
float inRoom(vec3 P, vec3 N){ vec2 u = (P.xz+N.xz*.17-uAreaC)/${AREA}.+.5; vec4 r = texture2D(tRoom,u); float y = P.y+N.y*.15; return smoothstep(-.05,.05,r.r)*step(-r.g-.45,y)*step(y,r.b+.3); }
/** x: open to the falling snow, y: how much sky is seen (soft), both 0..1 */
vec2 shelter(vec3 P){ vec2 u = (P.xz-uAreaC)/${AREA}.+.5; if (any(lessThan(u,vec2(.004)))||any(greaterThan(u,vec2(.996)))) return vec2(1.); vec4 c = texture2D(tOcc,u); float e = smoothstep(-1.5,-.5,P.y-c.r), s = smoothstep(-2.7,-.4,P.y-c.b);
  float can = 1.-c.a*(1.-smoothstep(1.5,5.,P.y-c.r)); return vec2(e*(.35+.65*s), mix(.30,1.,.35*e+.65*s)*mix(.80,1.,can)); }
`;
/** adds the fine relief d (tangent space) read at uv on the surface point P */
const PERTURB = /* glsl */`
vec3 fine(vec3 P, vec3 N, vec2 uv, vec2 d){ vec3 px = dFdx(P), py = dFdy(P); vec2 ux = dFdx(uv), uy = dFdy(uv); vec3 a = cross(py,N), b = cross(N,px), T = a*ux.x+b*uy.x, B = a*ux.y+b*uy.y; float k = inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); return normalize(N+(T*d.x+B*d.y)*k); }
`;
const WIND = /* glsl */`
uniform float uTime, uWind; uniform vec2 uWindDir; uniform vec3 uPlayer;
${GUST}vec3 windOffset(vec3 w, float k){ float g = .26+1.30*gustAt(w.xz, uWindDir, uTime), a = uTime*1.25 + w.x*.21 + w.z*.17;
  vec3 o = vec3(uWindDir.x,0.,uWindDir.y)*(g*.22*uWind) + vec3(sin(a)+.4*sin(a*2.3+w.y), .22*sin(a*1.7+w.x), cos(a*.83)+.4*sin(a*2.9+w.y*1.3))*.07*g*(.35+uWind);
  o += vec3(sin(uTime*5.3+w.x*9.+w.y*7.), sin(uTime*6.1+w.z*8.), cos(uTime*4.7+w.z*9.))*.010*g*uWind; vec3 d = w-uPlayer; d.y -= .5; float r = length(d); o += d/max(r,.1)*.3*smoothstep(1.1,.2,r); return o*k; }
`;
const CLIP = (leaf, actor, rad) => /* glsl */`
{ float dn = ign2(gl_FragCoord.xy); ${leaf ? 'if (vFade < 1. && (vFade >= 0. ? dn > vFade : dn < -vFade)) discard;' : `if (vFade < 1.) { float ft = smoothstep(.38,.62,abs(vFade)), fn = smoothstep(.22,.78, vnoise(gl_FragCoord.xy*.085)*.70+vnoise(gl_FragCoord.xy*.21+7.)*.30); if (vFade >= 0. ? fn >= ft : fn < ft) discard; }      // solid things change model in soft patches and within a few steps: a fine screen pattern reads as wire netting to whoever stands still there`}
  if (uMirror < .5) { vec3 cd = vWPos-cameraPosition; float cl = length(cd); ${actor ? 'if (dn > smoothstep(.30,.62,cl)*1.02) discard;' : `
  if (uFocus.w > .5) { vec3 a = uFocus.xyz-cameraPosition; float L = length(a); a /= L; float t = dot(cd,a), r = length(cd-a*t); float k = smoothstep(${(rad * .5).toFixed(2)},${rad.toFixed(2)}, r + max(0.,t-(L-1.1))*2.5 + max(0.,.0-t)*9.); ${leaf ? 'k = min(k, smoothstep(.5,1.5,cl));' : ''} if (dn > k*1.02) discard; }`} } }
`;
const LIGHTING = /* glsl */`
varying vec3 vViewPosition;
struct LambertMaterial { vec3 diffuseColor; float specularStrength; };
void RE_Direct_Lambert(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight){
  float nl = dot(geometryNormal, directLight.direction), ndv = saturate(dot(geometryNormal,geometryViewDir)), bk = saturate(dot(-geometryViewDir, directLight.direction)*.6+.4), w = saturate((nl+gWrap)/(1.+gWrap)); vec3 irr = w*directLight.color;
#ifdef K_SKIN
  irr = saturate((vec3(nl)+vec3(.40,.17,.09))/vec3(1.40,1.17,1.09))*directLight.color; irr += directLight.color*vec3(1.,.24,.10)*(pow(bk,4.)*pow(1.-ndv,1.5)*.75);                            // light runs under the skin: red terminator, glowing ears and nostrils
#elif defined(K_CLOTH)
  irr += directLight.color*pow(1.-ndv,3.)*(.25+.75*w)*.55;                                                          // the nap of the cloth catches grazing light
#endif
  irr *= mix(vec3(1.), mix(vec3(.50,.76,1.16), vec3(1.), smoothstep(-.18,.50,nl)), gSnow);                            // blue under the skin of the snow
  irr += directLight.color*vec3(.55,.80,1.)*gSnow*(pow(bk,5.)*pow(1.-ndv,2.)*.35);                                   // thin lips of snow let the sun through
  irr += directLight.color*gBack*pow(bk, 3.);
  reflectedLight.directDiffuse += irr*BRDF_Lambert(material.diffuseColor);
  vec3 h = normalize(directLight.direction+geometryViewDir); float a = gRough*gRough+.002, nh = saturate(dot(geometryNormal,h)), d = nh*nh*(a*a-1.)+1.; reflectedLight.directSpecular += directLight.color*saturate(nl*1.5)*min(a*a/(3.14*d*d), 40.)*mix(gSpec,1.,pow(1.-saturate(dot(h,geometryViewDir)),5.))*.28*HAIR_OFF;
#ifdef K_HAIR
  float th = dot(gT,h), sn = sqrt(max(0.,1.-th*th)), th2 = th+.16, sn2 = sqrt(max(0.,1.-min(1.,th2*th2))); reflectedLight.directSpecular += directLight.color*saturate(nl*.8+.3)*(pow(sn,110.)*.035+pow(sn2,26.)*.20*(material.diffuseColor+.015));      // two bands across the strands: one clear, one in the colour of the hair
#endif
}
void RE_IndirectDiffuse_Lambert(const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight){ reflectedLight.indirectDiffuse += irradiance*BRDF_Lambert(material.diffuseColor); }
#define RE_Direct RE_Direct_Lambert
#define RE_IndirectDiffuse RE_IndirectDiffuse_Lambert
`;
const AMBIENT = (extra = '') => /* glsl */`
{ vec3 lN = normalize(wN), Lp; float near; vec3 V = normalize(cameraPosition-vWPos);
  vec3 amb = mix(mix(uGnd, uSky, lN.y*.5+.5), (uSky*.16+uRoomAmb)*(.75+.25*lN.y), gRoom)*mix(gVis, 1., gRoom);
  vec3 lamp = lampAt(vWPos+lN*.12, gRoom, Lp, near); float nl = saturate(dot(lN,Lp)*.58+.42); lamp *= nl*mix(nl,1.,.15)*1.3*mix(vec3(1.), vec3(.94,1.16,.72), gSnow);                                    // amber, not pink, on blue snow
#ifdef BODY
  lamp = mix(lamp, dot(lamp,vec3(.45,.45,.1))*vec3(1.42,.86,.50), .55);                                                                 // a red lantern must not dye a whole body
#endif
  reflectedLight.indirectDiffuse += (amb*3.14159+lamp)*BRDF_Lambert(material.diffuseColor)*gAO;
  // mirror-like part: the lamps and the sky on wet stone, lacquer, tiles and steel
  vec3 h = normalize(Lp+V); float a = max(gRough*gRough,.03), nh = saturate(dot(lN,h)), d = nh*nh*(a*a-1.)+1., fr = pow(1.-saturate(dot(lN,V)),5.);
  reflectedLight.directSpecular += lamp*min(a*a/(3.14*d*d),14.)*mix(gSpec,1.,fr*.6)*.42*(1.-gSnow)*HAIR_OFF;
#ifdef K_HAIR
  { float th = dot((vec4(gT,0.)*viewMatrix).xyz,h), sn = sqrt(max(0.,1.-th*th)); reflectedLight.directSpecular += (lamp*.7+uSky*.12*(1.-gRoom)*saturate(lN.y+.4))*(pow(sn,60.)*.03+pow(sn,16.)*.28*(material.diffuseColor+.012)); }
#elif defined(K_SKIN)
  reflectedLight.indirectDiffuse += lamp*vec3(.16,.03,.01)*(1.-saturate(dot(lN,Lp)))*material.diffuseColor;
#elif defined(K_CLOTH)
  reflectedLight.indirectDiffuse += (amb*1.6+lamp*.5)*pow(1.-saturate(dot(lN,V)),3.)*.35*(material.diffuseColor+.02);
#endif
  float gl = (1.-gRough); gl *= gl; if (gl > .015) { vec3 r = reflect(-V,lN); vec3 env = mix(texture2D(tSky, skyUV(r), 2.+gRough*4.).rgb*smoothstep(-.3,.15,r.y)*gVis*gVis, uRoomAmb*.6, gRoom); reflectedLight.indirectSpecular += env*(gSpec+(1.-gSpec)*fr*.8)*gl*1.6*gAO; }
  ${extra} }
`;
const FINISH = (rim = 0, emissive = '') => /* glsl */`
outgoingLight = reflectedLight.directDiffuse+reflectedLight.indirectDiffuse+reflectedLight.directSpecular*(1.-gSnow*.8)+reflectedLight.indirectSpecular+totalEmissiveRadiance;
${emissive}
${rim ? `{ vec3 V = normalize(cameraPosition-vWPos); float rm = pow(1.-saturate(dot(normalize(wN),V)), 3.2); outgoingLight += (uSky*mix(.55+.5*uNight,.16,gRoom)+uRoomAmb*.4*gRoom+uSunCol*.10*saturate(dot(uSunDir,-V)*.6+.4)*(1.-gRoom))*rm*${rim.toFixed(2)}*(.35+.65*saturate(wN.y+.6))*(.25+diffuseColor.rgb*1.6);
  outgoingLight += diffuseColor.rgb*(uSky*(.10+.42*uNight)*(1.-gRoom)+uRoomAmb*.9*gRoom)*(.45+.55*saturate(dot(normalize(wN),V))); }` : ''}
if (vWPos.y < uWater) { float wd = uWater-vWPos.y; outgoingLight = mix(outgoingLight*exp(-wd*vec3(1.3,.85,.65)), uDeep, 1.-exp(-wd*1.15)); }
outgoingLight = clamp(outgoingLight, vec3(0.), vec3(30.)); { vec4 fg = fogAt(vWPos); outgoingLight = mix(outgoingLight, fg.rgb, fg.a*(1.-gRoom*.6)); }
`;
const SNOW_C = 'vec3(.735,.79,.87)';
const WASHI = /* glsl */`
/** light through paper: fibres and clouds (c = green of the texture), a sheet that hangs a little loose, now and then a patched square */
float washi(vec2 uv, float c){ float t = pow(max(c,.05)/.737, 2.2)*(.93+.14*vnoise(uv*2.3+vRnd*31.)); vec2 g = uv*vec2(1.9,2.3)+floor(vRnd*97.), i = floor(g), f = fract(g)-.5-(vec2(h21(i+1.7),h21(i+5.3))-.5)*.36; if (h21(i+.5) > .90) { float a = (h21(i+9.1)-.5)*.16; f = vec2(f.x+a*f.y,f.y-a*f.x); vec2 d = abs(f)-(.17+.09*vec2(h21(i+3.1),h21(i+7.7))); float e = max(d.x,d.y); t *= mix(1.,.80,smoothstep(.005,-.005,e))*(1.-.12*smoothstep(.014,0.,abs(e))); } return t; }
`;
const SPARKLE = /* glsl */`
/** single crystals: every cell (about 3 pixels wide at any distance) holds one tiny mirror; L = direction of the light */
float sparkle(vec3 P, vec3 N, vec3 V, vec3 L){ float d = length(P-cameraPosition); if (d > 22.) return 0.; float c = exp2(ceil(log2(max(d,.7)*.0045))); vec2 q = P.xz/c, i = floor(q); float a = h21(i+.5), b = h21(i+7.31), g = h21(i*1.7+3.9); if (g < .55) return 0.; vec2 f = fract(q)-.5-(vec2(a,b)-.5)*.5;
  vec3 m = normalize(N+vec3(a-.5,(g-.77)*.9,b-.5)*2.4), h = normalize(L+V); return smoothstep(.975,.998,dot(m,h))*smoothstep(.34,.05,length(f))*smoothstep(22.,8.,d); }
`;

// red lacquer. vColor carries two hints: bluish = worn down to the bare wood ; brown (green far above red, never below blue) = boards to walk on, laid along U
const LACQUER = /* glsl */`
#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
{
#ifdef USE_MAP
  vec2 lU = vMapUv;
#else
  vec2 lU = vWPos.xz*.5;
#endif
  vec3 vc = vColor.rgb; float flat1 = step(.8, normalize(vWN).y), board = step(vc.b, vc.g)*smoothstep(1.65,1.95, vc.g/max(vc.r,.002)), px = length(fwidth(lU))*2.;
  if (board > .5) { vec2 q = vec2(lU.x*.45, lU.y*7.); float row = floor(q.y), qx = q.x+h21(vec2(row,3.7)), tn = h21(vec2(row,floor(qx))+.5), fx = fract(qx), fy = fract(q.y), gap = min(min(fx,1.-fx)*4.44, min(fy,1.-fy)*.286);      // boards 29 cm wide, 4.4 m long
    float line = (1.-smoothstep(.0018,.0018+px,gap))*min(1.,.006/px), soft = 1.-smoothstep(.0,.035,gap), grain = clamp(diffuseColor.r/.40,.45,1.35), big = vnoise(vLo*1.1+4.)*.6+vnoise(vLo*vec2(1.3,5.))*.4;
    vec3 c = mix(vec3(.112,.034,.019), vec3(.085,.030,.019), tn)*(.90+.20*h21(vec2(row,floor(qx))+9.1))*mix(1.,grain,.30)*(.90+.20*big);
    float walk = flat1*smoothstep(1.45,.25, abs(vLo.x)+(big-.5)*1.3)*(.75+.25*tn); c = mix(c, vec3(.165,.077,.043)*mix(1.,grain,.35), walk*.80);                                       // feet wear the colour off between the door and the altar, nowhere else
    diffuseColor.rgb = c*vc.g*1.08*(1.-.72*line)*(1.-.16*soft); }
  else { vec2 a = flat1 > .5 ? lU.yx*vec2(92.,8.) : vec2((vWPos.x+vWPos.z)*46.,vWPos.y*4.), b = flat1 > .5 ? lU.yx*vec2(220.,26.) : vec2((vWPos.x-vWPos.z)*110.,vWPos.y*13.); float up = vnoise(a)*.6+vnoise(b)*.4, bare = smoothstep(.12,.20,(vc.b-vc.r)*(1.25-up*1.5));
    diffuseColor.rgb = mix(diffuseColor.rgb*(vc+.42*(1.-max(vc.r,max(vc.g,vc.b)))), vec3(.150,.122,.098)*(.55+.9*up), bare*.85); } }
#endif
diffuseColor.rgb *= .90+.20*vRnd;`;

/** builds the shader of one material. o: { wind, leaf, actor, dust, terrain, water... } */
function patch(mat, o) {
  const { wind = false, leaf = 0, actor = false, dust = 1, snow = false, glow = 0, shoji = false, terrain = false, orm = null, rim = 0, rad = .5, rough = .85, metal = 0, clip = true, tint = !actor, det = null, foot = null, two = 0, cls = '', ice = false, fall = false, name = '' } = o; mat.userData.o = o; const D = det ? 1 : 0, own = { uRough: v(rough), uMet: v(metal), uDet: v(V3(...(det ?? [0, 1, 0]))), uFoot: v(new THREE.Vector4(...(foot ?? [0, 0, 0, 0]))) }, F = foot && foot.some(x => x > 0) && !actor;
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, own, { tOrm: { value: mat.userData.orm ?? null }, tGC, tGN }); const hasOrm = !!mat.userData.orm;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${NOISE}${wind ? WIND + 'attribute float _wind;' : ''}\nvarying vec3 vWPos, vWN; varying float vFade, vRnd; ${cls ? 'varying vec3 vOPos, vONor;' : ''}${o.lacquer ? 'varying vec2 vLo;' : ''}\n#ifdef USE_INSTANCING\nattribute float aFade;\n#endif`)
      .replace('#include <project_vertex>', /* glsl */`vFade = 1.; vRnd = .5; ${o.lacquer ? 'vLo = position.xz;' : ''} ${cls ? 'vOPos = position;\n#ifdef USE_SKINNING\nvOPos *= length((bindMatrixInverse*(skinMatrix*(bindMatrix*vec4(1.,0.,0.,0.)))).xyz);\n#endif\nvOPos *= length(modelMatrix[0].xyz); vONor = normal;' : ''} vec4 wPos4 = vec4(transformed,1.);
        #ifdef USE_INSTANCING
        vFade = aFade; wPos4 = instanceMatrix*wPos4; vRnd = h21(floor(instanceMatrix[3].xz*7.));${o.lacquer ? '\n#ifdef USE_MAP\nvMapUv += vec2(vRnd*7.3,vRnd*3.1);\n#endif\n#ifdef USE_NORMALMAP\nvNormalMapUv += vec2(vRnd*7.3,vRnd*3.1);\n#endif' : ''}
        #endif
        wPos4 = modelMatrix*wPos4; ${wind ? 'wPos4.xyz += windOffset(wPos4.xyz, _wind);' : ''} vWPos = wPos4.xyz; vWN = (vec4(transformedNormal,0.)*viewMatrix).xyz; vec4 mvPosition = viewMatrix*wPos4; gl_Position = projectionMatrix*mvPosition;`);
    let f = s.fragmentShader; const swap = (a, b) => { if (!f.includes(a)) console.warn('[materials] missing', a); f = f.replace(a, () => b); };
    swap('#include <common>', `#include <common>\n${FRAG}${glow || shoji ? WASHI : ''}${SPARKLE}${PERTURB}${cls ? 'varying vec3 vOPos, vONor;' : ''}${o.lacquer ? 'varying vec2 vLo;' : ''}${hasOrm ? 'uniform sampler2D tOrm;' : ''}${terrain ? 'uniform highp sampler2DArray tGC, tGN; uniform sampler2D tTrail; uniform vec4 uTrail;' : ''}`);
    swap('#include <lights_lambert_pars_fragment>', `${actor ? '#define BODY' : ''}\n${{ skin: '#define K_SKIN', cloth: '#define K_CLOTH', fur: '#define K_CLOTH', hair: '#define K_HAIR' }[cls] ?? ''}\n#define HAIR_OFF ${cls === 'hair' ? '.12' : '1.'}\n${LIGHTING}`);
    if (leaf) swap('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0'));          // cards keep the bent normal of their crown on both faces
    if (two) f = f.replace('#include <map_fragment>', `#include <map_fragment>\n#ifdef USE_MAP\nvec2 uv2 = mat2(.8,.6,-.6,.8)*vMapUv*.417+.37; float bk2 = smoothstep(.30,.70, vnoise(vWPos.xz*.37+vWPos.y*vec2(.31,.23)));\n{ vec3 c1 = texture2D(map,vMapUv).rgb; diffuseColor.rgb *= mix(vec3(1.), texture2D(map,uv2).rgb/max(c1,vec3(.02)), bk2*${two === 2 ? '.85' : '.6'}); }\n#endif`);
    swap('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nfloat gAO = 1.;' + (clip && !terrain ? CLIP(leaf, actor, rad) : ''));
    if (leaf) f = f.replace('#include <map_fragment>', '#include <map_fragment>\n#ifdef USE_MAP\n{ vec2 du = fwidth(vMapUv)*512.; diffuseColor.a *= 1.+max(0.,log2(max(du.x,du.y)))*.22; }\n#endif');
    if (o.lacquer) f = f.replace('#include <color_fragment>', LACQUER); else if (tint) f = f.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= .90+.20*vRnd;');
    if (terrain) f = f.replace('#include <color_fragment>', '');
    swap('#include <normal_fragment_maps>', /* glsl */`vec3 sN = normalize(normal);\n#include <normal_fragment_maps>
      vec3 gN = (vec4(sN,0.)*viewMatrix).xyz, wN = (vec4(normal,0.)*viewMatrix).xyz; gRoom = inRoom(vWPos,gN); vec2 sh = shelter(vWPos+vec3(gN.x*.45,.35,gN.z*.45)); gVis = sh.y; gRough = uRough; gSpec = mix(.04,.55,uMet); gBack = ${leaf ? (leaf * .5).toFixed(2) : '0.'}; gWrap = ${leaf ? '.4' : snow ? '.32' : actor ? '.12' : '.05'};
      ${hasOrm ? 'vec3 orm = texture2D(tOrm, vMapUv).rgb; gAO = mix(1.,orm.r,.85); gRough = clamp(orm.g,.08,1.); gSpec = mix(.04,.6,orm.b*uMet); gH = mix(orm.b,.5,uMet);' : ''}
      ${two === 2 ? '#ifdef USE_NORMALMAP_TANGENTSPACE\n{ vec3 n2 = texture2D(normalMap,uv2).xyz*2.-1.; n2.y = -n2.y; normal = normalize(mix(normal, normalize(tbn*n2), bk2*.8)); }\n#endif' : ''}
      ${D && !terrain ? DETAIL_UV.replace('DTONE', snow ? '.05' : '.30') : cls ? DETAIL_OBJ(cls) : ''}
      ${D || cls ? 'wN = (vec4(normal,0.)*viewMatrix).xyz;' : ''}
      ${cls === 'hair' ? HAIR_T : ''}
      ${F ? FOOTING : ''}
      ${terrain ? TERRAIN : ''}
      ${snow ? `gRoom *= 1.-sh.x; gSnow = 1.; gRough = .9; diffuseColor.rgb *= ${SNOW_C}*1.10;   /* snow under the open sky is never in a room: the box of an attic sticks out through a steep roof */ ` : ''}
      ${dust && !terrain && !snow && !glow ? /* glsl */`{ float n = vnoise(vWPos.xz*.9+vWPos.y*.6)*.6+vnoise(vWPos.xz*3.7+3.)*.28+vnoise(vWPos.zx*13.)*.12; ${actor ? 'float am = uBody*.9;' : 'float am = uSnow;'}
        ${actor || leaf ? 'float ed = 0.;' : 'vec3 fn = fwidth(gN); float ln = length(fn), ed = max(smoothstep(12.,40.,ln/(length(fwidth(vWPos))+1e-5)), smoothstep(.10,.45,ln));                 // rounded edges stay bare: no white pixel lines'}
        float sw = smoothstep(.0,.34, gN.y*.92+wN.y*.12+n*.40+(.5-gH)*.42-1.14+am*${leaf ? '.80' : '.72'})*sh.x*(1.-gRoom)*smoothstep(0.,.15,am)*${dust.toFixed(2)}*(1.-ed);
        ${F ? `if (hg < .8 && hg > -.6) { float top = (.05+.30*vnoise(vWPos.xz*1.3+5.)*vnoise(vWPos.xz*.37))*(.35+.9*uSnow)*(1.-gd.w*.75), dr = smoothstep(top+.022, top-.012, hg+(n-.5)*.16+(gH-.5)*.05)*smoothstep(.35,.8,sh.x)*(1.-gRoom)*step(.01,top); sw = max(sw, dr); sN = normalize(mix(sN, normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz), dr*.65)); }                 // snow blown against the foot of things` : ''}
        diffuseColor.rgb = mix(diffuseColor.rgb, ${SNOW_C}*(.90+.16*n), sw); normal = normalize(mix(normal,sN,sw*.80)); wN = (vec4(normal,0.)*viewMatrix).xyz; gSnow = sw; gRough = mix(gRough,.9,sw); gSpec = mix(gSpec,.04,sw); gWrap = mix(gWrap,.32,sw); gBack *= 1.-sw; }` : ''}
      ${terrain || glow || snow ? '' : /* glsl */`{ float rw = ${actor ? 'uBodyWet' : 'uRainWet*smoothstep(.12,.8,sh.x)*(1.-gRoom)'}*(1.-gSnow); if (rw > .01) { float up = saturate(gN.y), rn = smoothstep(.35,.65,vnoise(vec2((vWPos.x+vWPos.z)*7.,vWPos.y*.6)))*(1.-up); diffuseColor.rgb *= 1.-rw*(${leaf ? '.16' : actor ? '.30' : '.36'}+.10*rn); gRough = mix(gRough, ${actor ? 'max(.40,gRough*.72)' : 'max(.09,gRough*mix(.62-.18*rn,.30,up))'}, rw*${leaf ? '.6' : '1.'}); } }                 // rain: soaked, with darker runs down the walls`}`);
    swap('#include <lights_fragment_end>', AMBIENT(snow || terrain ? `reflectedLight.directSpecular += gSnow*(sparkle(vWPos,lN,V,uSunDir)*(reflectedLight.directDiffuse*9.+uSky*.12)+(dot(lamp,lamp) > .002 ? sparkle(vWPos+3.7,lN,V,Lp)*lamp*1.6 : vec3(0.)));${terrain ? STREAK : ''}` : ''));
    const em = glow ? /* glsl */`{ vec3 l0; float n0, n1; lampAt(vWPos,0.,l0,n0); lampAt(vWPos,1.,l0,n1); float on = smoothstep(.55,.85,max(n0,n1)); float fk = ${glow === 2 ? 'uFlick*(.85+.3*vnoise(vWPos.xz*9.+vec2(0.,uTime*3.)+vWPos.y*5.))' : '1.'}; vec3 V = normalize(cameraPosition-vWPos); float fc = .55+.45*abs(dot(normalize(wN),V)), dk = max(max(uNight,uDim),gRoom*.8); ${glow === 2 ? '' : `vec3 pc = diffuseColor.rgb;\n#ifdef USE_MAP\npc *= washi(vMapUv,texture2D(map,vMapUv).g)/vec3(.811,.737,.590);\n#endif\noutgoingLight = mix(outgoingLight*${glow === 1 ? 'vec3(.80,2.35,9.4)' : 'vec3(1.)'}, outgoingLight*.35, on*dk); on *= smoothstep(.02,.55,dk); pc *= mix(vec3(1.,.80,.62), vec3(1.), fc);`}
        outgoingLight = ${glow === 2 ? 'outgoingLight*.35 + diffuseColor.rgb*6.5*fk*mix(.42,1.,uNight)*on*fc' : 'outgoingLight + pc*1.85*mix(.45,1.,dk)*on*fc'}; }`
      : shoji ? /* glsl */`{ vec3 l0; float n0; vec3 li = lampAt(vWPos-gN*.45, 1., l0, n0); \n#ifdef USE_MAP\nli *= washi(vMapUv,texture2D(map,vMapUv).g); l0 = uSky*washi(vMapUv,texture2D(map,vMapUv).g);\n#else\nl0 = uSky;\n#endif\noutgoingLight += diffuseColor.rgb*(li*.10*(1.-gRoom) + l0*.55*gRoom*(1.-uNight*.7)); }` : ice ? /* glsl */`{ vec3 V = normalize(cameraPosition-vWPos); float t1 = vWPos.x*19.+vWPos.z*15., vein = vnoise(vec2(t1, vWPos.y*2.6)), fine1 = vnoise(vec2(t1*3.1, vWPos.y*9.)), bub = smoothstep(.72,.95,vnoise(vec2(t1*2., vWPos.y*21.))); vec3 n = normalize(normalize(wN)+vec3(vein-.5,(fine1-.5)*.5,.5-vein)*.55), r2 = refract(-V,n,.77); float nv = saturate(dot(n,V)), fr = pow(1.-nv,3.); vec3 env = texture2D(tSky, skyUV(vec3(r2.x,abs(r2.y)*.8+.1,r2.z)), 2.).rgb*gVis, h = normalize(uSunDir+V);
        outgoingLight = mix(outgoingLight*(.35+.6*vein), env*diffuseColor.rgb*vec3(.80,.95,1.05)*(.45+.75*vein), .55)+(uSky*(fr*.65+bub*.20))*gVis+reflectedLight.directDiffuse*(fr*.8+bub*.3)+uSunCol*pow(saturate(dot(n,h)),180.)*1.2*saturate(dot(reflectedLight.directDiffuse,vec3(2.))); }`
      : fall ? /* glsl */`{ float aa = length(cameraPosition-vWPos)*.0011, x = vWPos.x+vWPos.z*.7, y = vWPos.y*.55+uTime*4.2, s = vnoise(vec2(x*4.,y*.45))*.40+vnoise(vec2(x*11.+3.,y*.9))*.36+mix(.5,vnoise(vec2(x*29.+7.,y*1.8)),smoothstep(.035,.012,aa))*.24; if (s < .41) discard; outgoingLight *= mix(vec3(.30,.46,.58), vec3(.92,.97,1.), smoothstep(.41,.68,s)); }      // the thread of water that still runs over the frozen fall: strands, the ice shows between them` : '';
    f = f.replace('#include <aomap_fragment>', ''); swap('#include <opaque_fragment>', FINISH(rim, em) + '\n#include <opaque_fragment>'); f = f.replace('#include <fog_fragment>', '');
    s.fragmentShader = f;
  };
  const key = JSON.stringify([wind, leaf, actor, dust, snow, glow, shoji, terrain, rim, rad, clip, tint, !!o.lacquer, D, !!F, two, cls, ice, fall]); mat.customProgramCacheKey = () => key + !!mat.userData.orm; return mat;
}

// fine layer of the shared sets, read along their own uv
const DETAIL_UV = /* glsl */`
#ifdef USE_MAP
{ float dd = length(cameraPosition-vWPos); vec2 du = vMapUv*uDet.y, dx = dFdx(du), dy = dFdy(du); if (dd < 11. && uDet.z > 0.) { vec3 d = textureGrad(tDet, vec3(du,uDet.x), dx, dy).rgb*2.-1.; float k = uDet.z*smoothstep(11.,3.5,dd);
  #ifdef USE_NORMALMAP_TANGENTSPACE
  normal = normalize(normal+(tbn[0]*d.x-tbn[1]*d.y)*k*.85);
  #endif
  diffuseColor.rgb *= 1.+d.b*k*DTONE; gRough = clamp(gRough-d.b*k*.16,.06,1.); } }
#endif
`;
// the same for bodies: their atlas has no scale, so the layer is laid on the rest pose
const DETAIL_OBJ = c => /* glsl */`
{ float dd = length(cameraPosition-vWPos); if (dd < 7.) { vec3 an = abs(vONor); vec2 du = (an.z > an.x && an.z > an.y ? vOPos.xy : an.x > an.y ? vOPos.zy : vOPos.xz)*${{ skin: '17.', cloth: '9.', hair: '5.', fur: '6.' }[c]}; ${c === 'hair' || c === 'fur' ? 'du = du.yx;' : ''}
  vec2 dx = dFdx(du), dy = dFdy(du); float md = max(dot(dx,dx),dot(dy,dy)); if (md < .02) { vec3 d = textureGrad(tDet, vec3(du,${{ skin: '6.', cloth: '2.', hair: '0.', fur: '0.' }[c]}), dx, dy).rgb*2.-1.; float k = smoothstep(7.,2.,dd)*${{ skin: '.30', cloth: '.55', hair: '.6', fur: '.8' }[c]}; normal = fine(-vViewPosition, normal, du, d.xy*k); diffuseColor.rgb *= 1.+d.b*k*${c === 'skin' ? '.10' : '.24'}; gRough = clamp(gRough-d.b*k*.14,.08,1.); } } }
`;
// direction of the strands: the V axis of the uv on the surface
const HAIR_T = /* glsl */`
#ifdef USE_MAP
{ vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition); vec2 ux = dFdx(vMapUv), uy = dFdy(vMapUv); vec3 t = (py*ux.x-px*uy.x)*sign(ux.x*uy.y-ux.y*uy.x+1e-20); t -= normal*dot(t,normal); if (dot(t,t) > 1e-16) gT = normalize(normalize(t)+normal*(vnoise(vMapUv*vec2(260.,9.))-.5)*.35); }
#else
gT = normalize(cross(normal,vec3(1.,.01,0.)));
#endif
`;
// what the ground and the winter do to things: damp foot, moss, frost, trodden wood
const FOOTING = /* glsl */`
vec4 gd = groundAt(vWPos.xz); float hg = vWPos.y-gd.x; { float out1 = 1.-gRoom, m1 = vnoise(vWPos.xz*1.7+vWPos.y*1.1), m2 = vnoise(vWPos.zx*6.+vWPos.y*4.7); diffuseColor.rgb *= .90+.22*vnoise(vWPos.xz*.33+vWPos.y*vec2(.27,.41));
  float damp = uFoot.x*out1*smoothstep(.62,.04,hg+(m1-.5)*.36+(m2-.5)*.10)*step(-1.,hg); diffuseColor.rgb *= 1.-damp*.36; gRough *= 1.-damp*.28;
  float mo = uFoot.y*out1*smoothstep(1.7,.1,hg)*step(-1.,hg)*smoothstep(.50,.78, m1*.62+m2*.22+(.5-gH)*.60-gN.z*.10+max(gN.y,0.)*.10); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.095,.115,.042)*(.75+.6*m2), mo*.62); gRough = mix(gRough,.95,mo);
  float up = smoothstep(.75,.97,gN.y)*uFoot.w*smoothstep(1.4,.9,hg)*step(-.5,hg)*smoothstep(.35,.75,m1); diffuseColor.rgb *= 1.+up*.28; gRough *= 1.-up*.30;
  float fr = uFoot.z*out1*(.25+.75*uSnow)*sh.y*smoothstep(.42,.85, m1*.45+gH*.42+m2*.22)*(.45+.55*max(gN.y,0.))*(1.-damp); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.56,.64,.74), fr*.42); gRough = mix(gRough,.72,fr*.6); }
`;
// lanterns drawn out into long streaks on wet stone, broken by every slab
const STREAK = /* glsl */` if (gWet > .02 && gRoom < .5) { vec3 sn = normalize(mix(vec3(0.,1.,0.),lN,.55)), r = reflect(-V,sn); vec2 rh = normalize(r.xz+1e-5); float ry = max(r.y,.045); vec3 acc = vec3(0.);
  for (int i = 0; i < 4; i++) { float t = (.9+float(i)*.95)/ry; if (t > 34.) break; vec3 Q = vWPos+r*t; vec2 u = (Q.xz-uAreaC)/${AREA}.+.5; if (any(lessThan(u,vec2(.002)))||any(greaterThan(u,vec2(.998)))) break; u.y *= .5; vec4 A = texture2D(tLA,u); if (A.z < .02) continue; vec4 B = texture2D(tLB,u); vec2 o = A.xy/A.z; float pp = (o.x*rh.y-o.y*rh.x)/(.20+t*.035), dy = (A.w/A.z-Q.y)/(.75+t*.05), al = dot(o,rh)/(1.6+t*.12); acc += B.rgb*exp(-pp*pp-dy*dy-al*al); }
  float f2 = pow(1.-saturate(dot(sn,V)),4.); reflectedLight.directSpecular += acc*uLampK.x*gWet*vec3(1.,.84,.58)*(.05+.95*f2)*.36*gAO; }`;

// uvs: 1 m = .33 tile. Masks in vColor: path, snow depth, forest floor.
const TERRAIN = /* glsl */`
vec2 q = vWPos.xz; float dc = length(vWPos-cameraPosition), big = vnoise(q*.055)*.6+vnoise(q*.17+9.)*.4, mid = vnoise(q*.9)*.6+vnoise(q*2.7)*.4, slope = 1.-gN.y;
vec2 gx = dFdx(q), gy = dFdy(q); vec3 px = dFdx(vWPos), py = dFdy(vWPos);
#define TG(T,p,s,l) textureGrad(T, vec3((p)*(s),l), gx*(s), gy*(s))
float vr = vColor.r; if (dc < 70.) vr = mix(groundAt(q+(vec2(vnoise(q*.62+3.),vnoise(q.yx*.62+17.))-.5)*1.7+(vec2(vnoise(q*2.3+41.),vnoise(q.yx*2.3+29.))-.5)*.55).w, vr, smoothstep(45.,70.,dc));
float pM = smoothstep(.22,.55, vr+(mid-.5)*.22), pv = smoothstep(.84,.95, vr+(mid-.5)*.10), deep = vColor.g, wood = vColor.b, rM = smoothstep(.30,.50, slope+(big-.5)*.16);
if (dc < 45.) { vec2 wo = vec2(vnoise(q*1.7+3.)-.5, vnoise(q*1.7+21.)-.5)*1.3; vec2 a1 = shelter(vWPos+vec3(wo.x,.35,wo.y)), a2 = shelter(vWPos+vec3(-wo.y*.8,.35,wo.x*.8)); sh.x = sh.x*.25+a1.x*.4+a2.x*.35; }      // ragged edge of the dry strip under the eaves
vec4 gd = groundAt(q); float st = abs(gd.y), sw = gd.z*smoothstep(4.6,3.6,st), jt = (mid-.5)*.9+(big-.5)*.8, trod = sw*smoothstep(3.1,1.7,st+jt), track = trod*exp(-pow((st-.74+(big-.5)*.12)/.17,2.));           // the street: trodden middle, two cart tracks
float edge = smoothstep(uWater-.02,uWater+.30,vWPos.y+(mid-.5)*.14), cov = .92+.35*deep-.22*wood*mid, bh = .5;                    // how much snow lies here, 0..1 ; relief of what is under it
float lee = 0.; if (dc < 70.) { vec2 ou = (q-uAreaC)/${AREA}.+.5; float hb = texture2D(tOcc,ou).b-vWPos.y; lee = smoothstep(.06,.9,hb)*sh.x*smoothstep(.40,.72,gN.y)*step(-.6,texture2D(tOcc,ou).r*-1.+vWPos.y+.4); }      // drifts gather against whatever stands here, but not on a wall of rock
vec4 snC = TG(tGC,q,.21,0.), snC2 = TG(tGC,q.yx,.047,0.), snN = TG(tGN,q,.21,0.); vec3 base = vec3(.2), bN = vec3(.5,.5,1.); float bR = .9;
float pC = smoothstep(.26,.86, vColor.r+(mid-.5)*.30+(big-.5)*.16);
if (pM > 0. || rM > 0. || edge < 1. || cov*mix(.42,1.,sh.x)+(mid-.5)*.30 < .75) { float ly = wood > .50+.2*mid && vColor.r < .10 ? 2. : 1.; vec4 c = TG(tGC,q,.30,ly); base = c.rgb*(ly > 1.5 ? vec3(1.) : vec3(.86,.94,1.04)); bh = c.a; vec4 n = TG(tGN,q,.30,ly); bN = n.xyw; bR = n.z; }
if (pM > 0.) { vec4 c = TG(tGC,q,.27,1.), n = TG(tGN,q,.27,1.); float k = smoothstep(.0,.25, pM*1.25-(1.-c.a)*.25); base = mix(base,c.rgb,k); bh = mix(bh,c.a,k); bN = mix(bN,n.xyw,k); bR = mix(bR,n.z,k); cov = mix(cov, .43+.30*uSnow+.60*(big-.5), pC); }
if (pv > 0.) { vec4 c = TG(tGC,q,.3333,4.), n = TG(tGN,q,.3333,4.); float k = smoothstep(.0,.3, pv*1.3-(1.-c.a)*.3); vec3 c2 = TG(tGC,q.yx+.37,.1213,4.).rgb; base = mix(base,c.rgb*(.78+.26*mid)*(.80+.9*dot(c2,vec3(.4))),k); bh = mix(bh,c.a,k); bN = mix(bN,n.xyw,k); bR = mix(bR,n.z*.8,k);
  float cs = mix(.52+.30*uSnow+.55*(big-.5), .33+.26*uSnow+.50*(big-.5), smoothstep(3.7,1.9,st+jt)), cq = .15+.30*uSnow+.62*(big-.5); cov = mix(cov, mix(cq,cs,sw)-track*.36, pv*pC); }
if (rM > 0.) { vec3 bw = pow(abs(gN), vec3(5.)); bw /= bw.x+bw.y+bw.z; float k = .13; vec3 p3 = vWPos*k, dx = px*k, dy = py*k; vec4 c = textureGrad(tGC,vec3(p3.zy,3.),dx.zy,dy.zy)*bw.x+textureGrad(tGC,vec3(p3.xz,3.),dx.xz,dy.xz)*bw.y+textureGrad(tGC,vec3(p3.xy,3.),dx.xy,dy.xy)*bw.z, n = textureGrad(tGN,vec3(p3.zy,3.),dx.zy,dy.zy)*bw.x+textureGrad(tGN,vec3(p3.xz,3.),dx.xz,dy.xz)*bw.y+textureGrad(tGN,vec3(p3.xy,3.),dx.xy,dy.xy)*bw.z;
  float k3 = .031; vec3 c3 = textureGrad(tGC,vec3(p3.zy*k3/k+.31,3.),dx.zy*k3/k,dy.zy*k3/k).rgb*(bw.x+bw.y*.5)+textureGrad(tGC,vec3(p3.xy*k3/k+.17,3.),dx.xy*k3/k,dy.xy*k3/k).rgb*(bw.z+bw.y*.5); c.rgb = mix(c.rgb, c.rgb*c3*7.5, .55);                                       // the same rock four times larger breaks the repeat
  base = mix(base,c.rgb*(.75+.5*big),rM); bh = mix(bh,c.a,rM); bN = mix(bN,n.xyw,rM); bR = mix(bR,n.z,rM); cov -= smoothstep(.26,.62,slope+(c.g-.12)*.8+(n.w-.6)*.10)*1.1*(1.-.25*uSnow); }
cov = cov*mix(.42,1.,sh.x)+lee*.42; float sM = smoothstep(-.09-.06*uRainWet*(1.-.85*pv),.13+.06*uRainWet*(1.-.85*pv), (cov-.5)*1.35+(.5-bh)*mix(.42,.62,pv)*(1.-uRainWet*mix(.45,.12,pv))+(mid-.5)*mix(.30,.20,pv)+(vnoise(q*.8+53.)-.5)*uRainWet*mix(.50,.12,pv))*edge, thin = 1.-smoothstep(.42,.86,cov); float wet = max((1.-edge)*.8, max(pv*(.25+.75*uWet)*(.55+.45*max(trod,1.-gd.z)), pM*uWet*.35)*(1.-sM*.6));
float slush = sM*thin*max(trod,pC*.35)*smoothstep(.1,.5,uWet+.3); slush = max(slush, uRainWet*sh.x*sM*smoothstep(1.,.45,sM)*mix(.34,.45,pv));                                                                                                           // snow kneaded with water where people walk
// pressed snow: footprints and trails
vec3 tr = vec3(0.); float pr = 0.; { vec2 td = abs(q-uTrail.xy)*uTrail.z*2.; float in1 = (1.-smoothstep(.85,.98,max(td.x,td.y)))*smoothstep(34.,22.,dc); if (in1 > 0.) { vec2 tu = q*uTrail.z; float e = uTrail.w; vec2 c = texture2D(tTrail,tu).rg; float l = dot(texture2D(tTrail,tu-vec2(e,0.)).rg,vec2(-1.,.55)), r = dot(texture2D(tTrail,tu+vec2(e,0.)).rg,vec2(-1.,.55)), d = dot(texture2D(tTrail,tu-vec2(0.,e)).rg,vec2(-1.,.55)), u = dot(texture2D(tTrail,tu+vec2(0.,e)).rg,vec2(-1.,.55)); pr = c.r*in1; tr = vec3(l-r,0.,d-u)*1.5*in1; } }
sM *= 1.-pr*pM*.6; vec3 snA = mix(snC.rgb, snC2.rgb, .5); snA = ${SNOW_C}*(.55+.45*snA/vec3(.77,.83,.90))*(.93+.12*big); snA *= mix(vec3(1.), vec3(.66,.74,.86), pr*.8); snA = mix(snA, snA*vec3(.80,.82,.84), wood*.45*mid); snA *= mix(vec3(1.), vec3(.80,.86,.94), (1.-smoothstep(.0,.5,sM))*.8);      // thin edge: the ground shines through, blue
snA = mix(snA, vec3(.30,.335,.385)*(.75+.5*mid), slush*.72);
if (dc < 70. && max(pM,pv) > .05) { float lev = .05+.54*uPud*(1.-.5*uPud), low = (big-.5)*.50+(vnoise(q*.43+31.)-.5)*.50+(vnoise(q*1.9+5.)-.5)*.12-track*.20, hol = mix(bh,.5,max(smoothstep(12.,45.,dc)*.7,(1.-pv)*.75))*mix(.30,.44,pv)+low+.24;      // puddles: hol = height of the ground in the small, lev = how high the water stands; sheets of water may cover whole flagstones (chosen by the user on 24 December: do not dry them)
  gPud = smoothstep(.06,-.03,hol-lev)*smoothstep(.94,.985,gN.y)*max(pM,pv)*edge*smoothstep(.15,.8,sh.x)*(1.-rM)*(1.-sM*(.92-.40*uPud)); sM *= 1.-gPud; slush *= 1.-gPud; wet = max(wet,gPud); }
wet = max(wet, uRainWet*sh.x*max(pM,.5)*(1.-sM)*.9);
base *= mix(1.,.56,wet); diffuseColor.rgb = mix(base*(.85+.3*big), snA, sM);
vec2 nxy = mix((bN.xy*2.-1.)*mix(.95,.50,wet), (snN.xy*2.-1.)*mix(.85,.45,slush), sM), un = vec2(0.); if (dc < 60. && sM > 0.) un = vec2(vnoise(q*.75+.6)-vnoise(q*.75-.6), vnoise(q.yx*.75+5.6)-vnoise(q.yx*.75+4.4))*.13*sM*smoothstep(60.,20.,dc);
if (dc < 11.) { float k = smoothstep(11.,3.,dc); vec3 d = mix(TG(tDet,q,3.1,1.).rgb, TG(tDet,q,2.6,5.).rgb, sM)*2.-1.; nxy += d.xy*k*mix(.75*(1.-wet*.88),.55,sM); diffuseColor.rgb *= 1.+d.b*k*mix(.26,.07,sM); bR = clamp(bR-d.b*k*.14,.05,1.); }
{ float lip = sM*(1.-sM)*4.*smoothstep(26.,8.,dc)*(1.-slush); vec2 gs = vec2(dFdx(sM),dFdy(sM)); vec3 e = cross(py,gN)*gs.x+cross(gN,px)*gs.y; float el = length(e); if (el > 1e-9) wN = normalize(gN+vec3(nxy.x+un.x,0.,-nxy.y+un.y)+tr*sM-e/el*lip*.34*sign(dot(cross(px,py),gN))); else wN = normalize(gN+vec3(nxy.x+un.x,0.,-nxy.y+un.y)+tr*sM); }      // the snow ends in a small rounded lip
normal = normalize((viewMatrix*vec4(wN,0.)).xyz);
gAO = mix(bN.z*.5+.5, 1.-pr*.22, sM); gSnow = sM*(1.-slush*.75); gRough = mix(mix(bR,.13+.30*bR,wet), mix(.92,.34,slush), sM); gWrap = .32*gSnow; gSpec = mix(.04,.06,max(wet,slush)); gWet = max(wet*(1.-sM), slush*.55);
if (gPud > .01) { vec2 rp = uRain > .02 && dc < 26. ? rainRipples(q,uTime,uRain)*.22*smoothstep(26.,8.,dc) : vec2(0.); rp += (vec2(vnoise(q*9.+uTime*.7),vnoise(q.yx*9.-uTime*.6))-.5)*.014*uWind;
  for (int i = 0; i < 4; i++) { vec4 r = uSteps[i]; float s = uTime-r.z; if (s < 0. || s > 1.6) continue; vec2 d = q-r.xy; float l = length(d), w = l-.05-s*.62; rp += d/max(l,.03)*sin(w*34.)*exp(-w*w*70.)*r.w*pow(1.-s/1.6,2.)*.34; }
  vec3 pN = normalize(vec3(-rp.x,1.,-rp.y)), rV = reflect(normalize(vWPos-cameraPosition),pN); rV.y = max(rV.y,.02); float hid = 0., t = .8; vec3 Qh = vWPos; for (int i = 0; i < 6; i++) { vec3 Q = vWPos+rV*t; float k = smoothstep(0.,.7,texture2D(tOcc,Q.xz/${AREA}.+.5).r-Q.y); if (k > hid) { if (hid < .5) Qh = Q-rV*t*.22; hid = k; } t *= 1.85; }
  if (hid > .05) { vec3 l0; float n0; reflectedLight.indirectSpecular += lampAt(Qh,0.,l0,n0)*vec3(.9,.8,.75)*(.02+.98*pow(1.-saturate(rV.y),5.))*.020*hid*gPud; }                 // the fronts of the houses, as their lamps light them
  wN = normalize(mix(wN,pN,gPud)); normal = normalize((viewMatrix*vec4(wN,0.)).xyz); gRough = mix(gRough,.05+.16*uRain*smoothstep(8.,30.,dc),gPud); gSpec = mix(gSpec,.045,gPud); gAO = mix(gAO,1.,gPud); gVis = mix(gVis,1.-.32*hid,gPud); gWet = mix(gWet,.5,gPud); diffuseColor.rgb *= mix(1.,1.05,gPud); }
`;

// ---- public API -----------------------------------------------------------------------------------------------------------------------------
const cache = new Map(); let a2c = true; export const setAlphaToCoverage = on => { a2c = on; for (const m of cache.values()) if (m.userData.o?.leaf) { m.alphaToCoverage = on; m.needsUpdate = true; } };
function build(src, name, { wind = false, actor = false }) {
  const col = !!src.vertexColors, own = /^(leaf_|skin_|cloth_|hair_|fur_)/.test(name) && !src.isStandIn && (!PAL[name] || src.map), dbl = src.side === THREE.DoubleSide || src.isStandIn; let m; const base = { vertexColors: col, side: dbl ? THREE.DoubleSide : THREE.FrontSide };
  const L = (p, o) => patch(new THREE.MeshLambertMaterial({ ...base, ...p }), { wind, actor, rim: actor ? 1 : 0, col, ...o });
  if (name.startsWith('glow_')) { m = L({ color: new THREE.Color('#' + (GLOW[name] ?? 'ffb45c')) }, { glow: /fire/.test(name) ? 2 : /red/.test(name) ? 3 : 1, dust: 0, rad: .3 }); if (name === 'glow_paper') waiting.push(shared('shoji').then(t => { if (t.map) { m.map = t.map; m.needsUpdate = true; } })); return m; }
  if (name.startsWith('glass_')) return L({ color: src.color?.clone?.() ?? 0xaaccdd, transparent: true, opacity: Math.min(src.opacity ?? .3, .45), depthWrite: false }, { dust: 0, rough: .12 });
  if (own) { const maps = { map: src.map ?? null, normalMap: src.normalMap ?? null }; for (const t of [src.map, src.normalMap, src.roughnessMap]) if (t) t.anisotropy = aniso; const leaf = name.startsWith('leaf_');
    m = leaf ? L({ ...maps, side: THREE.DoubleSide, alphaTest: .42, alphaToCoverage: a2c, color: src.color?.clone() ?? 0xffffff }, { leaf: 1, rad: 1.0, dust: .45 }) : L({ ...maps, color: src.color?.clone() ?? 0xffffff, side: /hair|fur|cloth/.test(name) ? THREE.DoubleSide : base.side, alphaTest: src.alphaTest || (src.transparent ? .4 : 0) }, { rough: /skin/.test(name) ? .55 : .85, dust: /skin/.test(name) ? 0 : 1, cls: name.split('_')[0] });
    if (src.roughnessMap && src.map) m.userData.orm = src.roughnessMap; return m; }
  const pal = PAL[name], color = pal ? new THREE.Color('#' + pal) : src.color?.isColor ? src.color.clone() : new THREE.Color(0x8d8f94), metal = /^metal/.test(name) ? 1 : 0;
  if (name === 'water_fall') return L({ color }, { fall: true, rough: .35, dust: 0 });
  if (name === 'ice') return L({ color }, { ice: true, rough: .12, dust: .25 });
  m = L({ color, ...(pal ? {} : { map: src.map ?? null, normalMap: src.normalMap ?? null }) }, { lacquer: name === 'wood_red', snow: name === 'snow_cap', shoji: /^(shoji|paper_washi)$/.test(name), det: DET[name] ?? null, foot: pal || name === 'metal_steel' ? FOOT(name) : null, two: pal && !src.isStandIn ? TWO[name] ?? 0 : 0, metal, rough: ROUGH[name] ?? .85, leaf: name === 'leaf_standin' ? .5 : 0, rad: name === 'leaf_standin' ? 1 : .5 });
  if (name === 'bark_sugi' && src.map) waiting.push(shared('bark_a').then(t => { if (!t.map) return; const own = q => { if (!q) return null; q = q.clone(); q.repeat.set(.5, 1); q.needsUpdate = true; return q; }; m.map = own(t.map); m.normalMap = own(t.normalMap); m.normalScale.set(1, -1); m.userData.orm = t.orm; m.color.setRGB(5.4, 4.1, 3.5); m.needsUpdate = true; }));
  if (pal && !src.isStandIn && name !== 'leaf_standin') waiting.push(detailTexture(), shared(name).then(t => { if (t.map) { m.map = t.map; m.color.set(0xffffff); if (t.normalMap) { m.normalMap = t.normalMap; m.normalScale.set(1, -1); } m.userData.orm = t.orm; m.needsUpdate = true; } }));
  return m;
}
/** glTF material (or a stand-in { name }) -> game material, chosen by its name. opts: { wind, name, skinned } */
export function gameMaterial(src, { name = src.name || 'plain', wind = false, skinned = false } = {}) {
  const sharedName = PAL[name] || GLOW[name], id = [sharedName ? name : src.uuid ?? name, +wind, +skinned, +!!src.vertexColors, +!!src.isStandIn, src.side ?? 9].join(); if (cache.has(id)) return cache.get(id);
  const m = build(src, name, { wind, actor: skinned }); m.name = name; cache.set(id, m); return m;
}
/** material of a character or prop that is not instanced */
export const actorMaterial = (src, opts) => gameMaterial(src, { ...opts, skinned: true });
/** the height field as a texture, with the signed distance to the middle of the streets: snow drifts, damp walls and cart tracks need to know where the ground is */
function groundMap(W) {
  if (!W?.field) return; const { field, N, S } = W, c = S / (N - 1), A = new Float32Array(N * N * 4); for (let k = 0; k < N * N; k++) A.set([field[k * 4], 9, 0, field[k * 4 + 1]], k * 4);
  for (const p of W.layout?.paths ?? []) for (let i = 1; i < p.length; i++) { const [ax, az] = p[i - 1], [bx, bz] = p[i], dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1, open = [-6, 6].some(o => W.sample((ax + bx) / 2 + dz / L * o, (az + bz) / 2 - dx / L * o, 1) > .7), // a square, not a street
     R = 6, i0 = Math.max(0, Math.floor((Math.min(ax, bx) - R + S / 2) / c)), i1 = Math.min(N - 1, Math.ceil((Math.max(ax, bx) + R + S / 2) / c)), j0 = Math.max(0, Math.floor((Math.min(az, bz) - R + S / 2) / c)), j1 = Math.min(N - 1, Math.ceil((Math.max(az, bz) + R + S / 2) / c));
    for (let j = j0; j <= j1; j++) for (let k = i0; k <= i1; k++) { const x = k * c - S / 2 - ax, z = j * c - S / 2 - az, t = (x * dx + z * dz) / (L * L), o = (j * N + k) * 4; if (t < -.02 && i === 1 || t > 1.02 && i === p.length - 1) continue; const u = Math.min(1, Math.max(0, t)), ex = x - dx * u, ez = z - dz * u, d = Math.hypot(ex, ez); if (d < R && d < Math.abs(A[o + 1])) { A[o + 1] = d * (x * dz - z * dx < 0 ? -1 : 1); A[o + 2] = open ? 0 : 1; } } }
  const H = new Uint16Array(A.length); for (let i = 0; i < A.length; i++) H[i] = THREE.DataUtils.toHalfFloat(A[i]); const t = new THREE.DataTexture(H, N, N, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.tGround.value = t; U.uGroundN.value.set(N, S);
}
export function terrainMaterial(W) { groundMap(W); waiting.push(groundTextures(), detailTexture()); const m = patch(new THREE.MeshLambertMaterial({ vertexColors: true }), { terrain: true, dust: 0, tint: false, clip: false }); m.vertexColors = true; m.name = 'terrain'; return m; }

// ---- three.js chunks: a calm, noise-free shadow filter for every material (ours and the built-in ones) -----------------------------------------
{ const k = 'shadowmap_pars_fragment', src = THREE.ShaderChunk[k], a = src.indexOf('vec2 texelSize = vec2( 1.0 ) / shadowMapSize;'), b = src.indexOf(') * 0.2;', a);
  if (a > 0 && b > 0) THREE.ShaderChunk[k] = src.slice(0, a) + /* glsl */`
    vec2 ts = vec2(1.)/shadowMapSize, uvs = shadowCoord.xy*shadowMapSize, bs = floor(uvs+.5), st = uvs+.5-bs; bs = (bs-.5)*ts;                                  // 5x5 tent, 9 bilinear taps
    vec3 uw = vec3(4.-3.*st.x, 7., 1.+3.*st.x), uo = vec3((3.-2.*st.x)/uw.x-2., (3.+st.x)/uw.y, st.x/uw.z+2.), vw = vec3(4.-3.*st.y, 7., 1.+3.*st.y), vo = vec3((3.-2.*st.y)/vw.x-2., (3.+st.y)/vw.y, st.y/vw.z+2.); shadow = 0.;
    for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) shadow += uw[i]*vw[j]*texture(shadowMap, vec3(bs+vec2(uo[i],vo[j])*ts*shadowRadius, shadowCoord.z));
    shadow /= 144.; vec2 fe = abs(shadowCoord.xy-.5); shadow = mix(shadow, 1., smoothstep(.44,.5,max(fe.x,fe.y)))` + src.slice(b + ') * 0.2'.length); else console.warn('[materials] shadow chunk not found'); }
