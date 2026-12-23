// The surfaces of the game: glTF materials (or stand-ins) -> one Lambert-based shader with our own light model.
// Snow dusting, sky shelter, rooms, lamp field, wind, underwater tint, fog, dithered LOD fade: everything a surface needs to know about the world is here.
import * as THREE from 'three';

const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), C3 = (r, g, b) => new THREE.Color().setRGB(r, g, b), v = value => ({ value });
/** uniforms shared by every material, written by the render system */
export const U = {
  uTime: v(0), uPlayer: v(V3(0, -99, 0)), uSunDir: v(V3(.4, .7, .3)), uWind: v(1), uWindDir: v(new THREE.Vector2(.8, .6)), uSnow: v(.5), uSnowing: v(0), uBody: v(0), uNight: v(0), uWet: v(.5),
  uSunCol: v(C3(1, 1, 1)), uSky: v(C3(.5, .6, .8)), uGnd: v(C3(.3, .35, .4)), uFogCol: v(C3(.6, .7, .8)), uFogHi: v(C3(.5, .6, .8)), uFogSun: v(C3(0, 0, 0)), uFogP: v(new THREE.Vector4(.002, .001, 16, .96)), uRoomAmb: v(C3(.3, .2, .12)),
  uLampK: v(new THREE.Vector2(1, 1)), uFlick: v(1), uFocus: v(new THREE.Vector4(0, 0, 0, 0)), uWater: v(0), uDeep: v(C3(.02, .05, .09)), uMirror: v(0),
  tLA: v(null), tLB: v(null), tRoom: v(null), tOcc: v(null), tSky: v(null), tTrail: v(null), uTrail: v(new THREE.Vector4(0, 0, 1 / 72, 0)),
};
export const AREA = 448;                      // metres covered by the top-down maps (lamps, rooms, shelter), centred on the origin
const blank = (r, g, b, a) => { const t = new THREE.DataTexture(new Float32Array([r, g, b, a]), 1, 1, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; };
U.tLA.value = blank(0, 0, 0, 0); U.tLB.value = blank(0, 0, 0, 0); U.tRoom.value = blank(-9, 999, -999, 0); U.tOcc.value = blank(-99, -99, -99, 0); U.tSky.value = blank(.5, .6, .8, 1); U.tTrail.value = blank(0, 0, 0, 0);

// ---- shared textures ------------------------------------------------------------------------------------------------------------------------
const PAL = { wood_dark: '3b2c24', wood_red: 'b02a1e', wood_light: '93734f', wood_floor: '6b4c35', plaster_white: 'd9d4c8', plaster_ochre: 'b08a5c', tile_roof: '2e3743', thatch: '7c6748', shoji: 'efe4c8', tatami: 'b5a56e', stone_block: '7d838b', stone_paving: '6f757e', rock_a: '5d636c', metal_dark: '2b2d31', metal_gold: 'c79a3e', fabric_red: 'a3231d', fabric_indigo: '26334f', fabric_kotatsu: '8c2226', straw: 'b89a5e', snow_cap: 'e6edf5', bark_a: '4a3d35', leaf_standin: '31493f' };
const GLOW = { glow_paper: 'ffac6a', glow_red: 'ff4a22', glow_fire: 'ff8a30' };
const ROUGH = { metal_dark: .45, metal_gold: .32, wood_floor: .5, tile_roof: .55, stone_paving: .6, wood_red: .62, snow_cap: .9 };
const BASE = import.meta.env.BASE_URL, bank = new Map(), waiting = [];
let maxSize = 2048, aniso = 8;
export const setTextureLimits = (s, a) => { maxSize = s; aniso = a; };
async function image(file, size) {
  try { const r = await fetch(`${BASE}textures/${file}.webp`); if (!r.ok || !/image/.test(r.headers.get('content-type') || 'image')) return null; const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), s = size ?? Math.min(maxSize, b.width); if (b.width === s && b.height === s) return b; const c = await createImageBitmap(b, { resizeWidth: s, resizeHeight: s, resizeQuality: 'high' }); b.close(); return c; } catch { return null; }
}
const texture = (img, srgb) => { if (!img) return null; const t = new THREE.Texture(img); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
const shared = name => { if (!bank.has(name)) bank.set(name, Promise.all(['col', 'nrm', 'orm'].map(k => image(`${name}_${k}`))).then(([c, n, o]) => ({ map: texture(c, true), normalMap: texture(n), orm: texture(o) }))); return bank.get(name); };
/** resolves when every texture asked for so far is on its material */
export const texturesReady = () => Promise.all(waiting);

// terrain: one array texture for colours, one for normals (rgb = normal xy + roughness)
const LAYERS = ['ground_snow', 'ground_path', 'ground_dirt', 'rock_a', 'stone_paving'], LPAL = ['e3ebf4', '8d959f', '4d443d', '5d636c', '6f757e'];
const ARR = 1024, tGC = v(null), tGN = v(null);
{ const flat = (hex, srgb) => { const a = new Uint8Array(hex.length * 4); hex.forEach((h, i) => a.set([...[0, 2, 4].map(k => parseInt(h.slice(k, k + 2), 16)), 255], i * 4)); const t = new THREE.DataArrayTexture(a, 1, 1, hex.length); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; }; tGC.value = flat(LPAL, true); tGN.value = flat(['8080dc', '808099', '8080dc', '8080cc', '808090'], false); }
async function groundTextures() {
  const col = await Promise.all(LAYERS.map(n => image(n + '_col', ARR))), nrm = await Promise.all(LAYERS.map(n => image(n + '_nrm', ARR))), orm = await Promise.all(LAYERS.map(n => image(n + '_orm', ARR))); if (!col.some(Boolean)) return false;
  const c = new OffscreenCanvas(ARR, ARR), x = c.getContext('2d', { willReadFrequently: true }), A = new Uint8Array(ARR * ARR * 4 * LAYERS.length), B = new Uint8Array(ARR * ARR * 4 * LAYERS.length), get = (im, fb) => { x.fillStyle = fb; x.fillRect(0, 0, ARR, ARR); if (im) x.drawImage(im, 0, 0); return x.getImageData(0, 0, ARR, ARR).data; };
  LAYERS.forEach((_, i) => { const o = i * ARR * ARR * 4; A.set(get(col[i], '#' + LPAL[i]), o); const r = get(orm[i], '#ffdc00').slice(), n = get(nrm[i], '#8080ff'); for (let k = 0; k < n.length; k += 4) { B[o + k] = n[k]; B[o + k + 1] = n[k + 1]; B[o + k + 2] = r[k + 1]; B[o + k + 3] = r[k]; } });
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
vec3 lampAt(vec3 P, float room, out vec3 L, out float near){ L = vec3(0.,1.,0.); near = 0.; vec2 u = P.xz/${AREA}.+.5; if (any(lessThan(u,vec2(.002)))||any(greaterThan(u,vec2(.998)))) return vec3(0.); u.y = u.y*.5 + (room > .5 ? .5 : 0.);
  vec4 A = texture2D(tLA,u); if (A.z < 2e-4) return vec3(0.); vec4 B = texture2D(tLB,u); vec2 o = A.xy/A.z; float h = A.w/A.z - P.y, r2 = dot(o,o), d2 = r2+h*h; L = vec3(o.x,h,o.y)/sqrt(d2+.30);
  float att = (r2+3.5)/(3.5*(d2+1.05))*smoothstep(9.,3.,abs(h)); near = A.z; return B.rgb*att*mix(1.,uFlick,clamp(B.a/A.z,0.,1.))*(room > .5 ? uLampK.y : uLampK.x); }
`;
const FRAG = /* glsl */`
uniform float uTime, uWind, uSnow, uSnowing, uBody, uNight, uWet, uWater, uMirror; uniform vec3 uPlayer, uSunCol, uSky, uGnd, uRoomAmb, uDeep; uniform vec4 uFocus;
uniform sampler2D tRoom, tOcc, tSky; varying vec3 vWPos, vWN; varying float vFade; varying float vRnd;
${NOISE}${ATMO}${LAMPS}
float gWrap = 0., gRough = .85, gSpec = .04, gSnow = 0., gBack = 0., gSun = 1., gRoom = 0., gVis = 1.;
float inRoom(vec3 P, vec3 N){ vec2 u = (P.xz+N.xz*.17)/${AREA}.+.5; vec4 r = texture2D(tRoom,u); float y = P.y+N.y*.15; return smoothstep(-.05,.05,r.r)*step(-r.g-.45,y)*step(y,r.b+.3); }
/** x: open to the falling snow, y: how much sky is seen (soft), both 0..1 */
vec2 shelter(vec3 P){ vec2 u = P.xz/${AREA}.+.5; if (any(lessThan(u,vec2(.004)))||any(greaterThan(u,vec2(.996)))) return vec2(1.); vec4 c = texture2D(tOcc,u); float e = smoothstep(-1.5,-.5,P.y-c.r), s = smoothstep(-2.7,-.4,P.y-c.b);
  float can = 1.-c.a*(1.-smoothstep(1.5,5.,P.y-c.r)); return vec2(e*(.35+.65*s), mix(.30,1.,.35*e+.65*s)*mix(.80,1.,can)); }
`;
const WIND = /* glsl */`
uniform float uTime, uWind; uniform vec2 uWindDir; uniform vec3 uPlayer;
vec3 windOffset(vec3 w, float k){ float g = .25+.95*vnoise(w.xz*.05 - uTime*uWindDir*.42), a = uTime*1.25 + w.x*.21 + w.z*.17;
  vec3 o = vec3(uWindDir.x,0.,uWindDir.y)*(g*.22*uWind) + vec3(sin(a)+.4*sin(a*2.3+w.y), .22*sin(a*1.7+w.x), cos(a*.83)+.4*sin(a*2.9+w.y*1.3))*.07*g*(.35+uWind);
  o += vec3(sin(uTime*5.3+w.x*9.+w.y*7.), sin(uTime*6.1+w.z*8.), cos(uTime*4.7+w.z*9.))*.010*g*uWind; vec3 d = w-uPlayer; d.y -= .5; float r = length(d); o += d/max(r,.1)*.3*smoothstep(1.1,.2,r); return o*k; }
`;
const CLIP = (leaf, actor, rad) => /* glsl */`
{ float dn = ign2(gl_FragCoord.xy); if (vFade < 1. && (vFade >= 0. ? dn > vFade : dn < -vFade)) discard;
  if (uMirror < .5) { vec3 cd = vWPos-cameraPosition; float cl = length(cd); ${actor ? 'if (dn > smoothstep(.30,.62,cl)*1.02) discard;' : `
  if (uFocus.w > .5) { vec3 a = uFocus.xyz-cameraPosition; float L = length(a); a /= L; float t = dot(cd,a), r = length(cd-a*t); float k = smoothstep(${(rad * .5).toFixed(2)},${rad.toFixed(2)}, r + max(0.,t-(L-1.1))*2.5 + max(0.,.0-t)*9.); ${leaf ? 'k = min(k, smoothstep(.5,1.5,cl));' : ''} if (dn > k*1.02) discard; }`} } }
`;
const LIGHTING = /* glsl */`
varying vec3 vViewPosition;
struct LambertMaterial { vec3 diffuseColor; float specularStrength; };
void RE_Direct_Lambert(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight){
  float nl = dot(geometryNormal, directLight.direction), w = saturate((nl+gWrap)/(1.+gWrap)); vec3 irr = w*directLight.color;
  irr *= mix(vec3(1.), mix(vec3(.62,.80,1.12), vec3(1.), smoothstep(-.1,.55,nl)), gSnow);                            // faint blue under the skin of the snow
  irr += directLight.color*gBack*pow(saturate(dot(-geometryViewDir, directLight.direction)*.6+.4), 3.);
  reflectedLight.directDiffuse += irr*BRDF_Lambert(material.diffuseColor);
  vec3 h = normalize(directLight.direction+geometryViewDir); float a = gRough*gRough+.002, nh = saturate(dot(geometryNormal,h)), d = nh*nh*(a*a-1.)+1.; reflectedLight.directSpecular += directLight.color*saturate(nl*1.5)*min(a*a/(3.14*d*d), 40.)*mix(gSpec,1.,pow(1.-saturate(dot(h,geometryViewDir)),5.))*.28;
}
void RE_IndirectDiffuse_Lambert(const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight){ reflectedLight.indirectDiffuse += irradiance*BRDF_Lambert(material.diffuseColor); }
#define RE_Direct RE_Direct_Lambert
#define RE_IndirectDiffuse RE_IndirectDiffuse_Lambert
`;
const AMBIENT = (extra = '') => /* glsl */`
{ vec3 lN = normalize(wN), Lp; float near; vec3 V = normalize(cameraPosition-vWPos);
  vec3 amb = mix(mix(uGnd, uSky, lN.y*.5+.5), (uSky*.16+uRoomAmb)*(.75+.25*lN.y), gRoom)*mix(gVis, 1., gRoom);
  vec3 lamp = lampAt(vWPos+lN*.12, gRoom, Lp, near); float nl = saturate(dot(lN,Lp)*.58+.42); lamp *= nl*mix(nl,1.,.15)*1.3;
  reflectedLight.indirectDiffuse += (amb*3.14159+lamp)*BRDF_Lambert(material.diffuseColor)*gAO;
  // mirror-like part: the lamps and the sky on wet stone, lacquer, tiles and steel
  vec3 h = normalize(Lp+V); float a = max(gRough*gRough,.03), nh = saturate(dot(lN,h)), d = nh*nh*(a*a-1.)+1., fr = pow(1.-saturate(dot(lN,V)),5.);
  reflectedLight.directSpecular += lamp*min(a*a/(3.14*d*d),14.)*mix(gSpec,1.,fr*.6)*.42*(1.-gSnow);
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
const SNOW_C = 'vec3(.80,.855,.93)';
const SPARKLE = /* glsl */`
float sparkle(vec3 P, vec3 V){ float d = length(P-cameraPosition); if (d > 16.) return 0.; vec2 q = P.xz*38., i = floor(q); float h = h21(i), g = h21(i+17.3); vec2 f = fract(q)-.5-(vec2(g,h)-.5)*.6; float tw = fract(h*7.+dot(V,vec3(5.3,3.1,4.7))*1.7+g); return smoothstep(.22,.0,length(f))*smoothstep(.93,.99,tw)*step(.72,h)*smoothstep(16.,4.,d)*smoothstep(.4,1.6,d); }
`;

/** builds the shader of one material. o: { wind, leaf, actor, dust, terrain, water... } */
function patch(mat, o) {
  const { wind = false, leaf = 0, actor = false, dust = 1, snow = false, glow = 0, shoji = false, terrain = false, orm = null, rim = 0, rad = .5, rough = .85, metal = 0, clip = true, tint = !actor } = o; mat.userData.o = o;
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { tOrm: { value: mat.userData.orm ?? null }, tGC, tGN }); const hasOrm = !!mat.userData.orm;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${NOISE}${wind ? WIND + 'attribute float _wind;' : ''}\nvarying vec3 vWPos, vWN; varying float vFade, vRnd;\n#ifdef USE_INSTANCING\nattribute float aFade;\n#endif`)
      .replace('#include <project_vertex>', /* glsl */`vFade = 1.; vRnd = .5; vec4 wPos4 = vec4(transformed,1.);
        #ifdef USE_INSTANCING
        vFade = aFade; wPos4 = instanceMatrix*wPos4; vRnd = h21(floor(instanceMatrix[3].xz*7.));
        #endif
        wPos4 = modelMatrix*wPos4; ${wind ? 'wPos4.xyz += windOffset(wPos4.xyz, _wind);' : ''} vWPos = wPos4.xyz; vWN = (vec4(transformedNormal,0.)*viewMatrix).xyz; vec4 mvPosition = viewMatrix*wPos4; gl_Position = projectionMatrix*mvPosition;`);
    let f = s.fragmentShader; const swap = (a, b) => { if (!f.includes(a)) console.warn('[materials] missing', a); f = f.replace(a, () => b); };
    swap('#include <common>', `#include <common>\n${FRAG}${SPARKLE}${hasOrm ? 'uniform sampler2D tOrm;' : ''}${terrain ? 'uniform highp sampler2DArray tGC, tGN; uniform sampler2D tTrail; uniform vec4 uTrail;' : ''}`);
    swap('#include <lights_lambert_pars_fragment>', LIGHTING);
    swap('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nfloat gAO = 1.;' + (clip && !terrain ? CLIP(leaf, actor, rad) : ''));
    if (leaf) f = f.replace('#include <map_fragment>', '#include <map_fragment>\n#ifdef USE_MAP\n{ vec2 du = fwidth(vMapUv)*512.; diffuseColor.a *= 1.+max(0.,log2(max(du.x,du.y)))*.22; }\n#endif');
    if (o.lacquer) f = f.replace('#include <color_fragment>', '#ifdef USE_COLOR\n{ vec3 vc = vColor.rgb; diffuseColor.rgb *= vc+.42*(1.-max(vc.r,max(vc.g,vc.b))); }\n#elif defined(USE_COLOR_ALPHA)\n{ vec3 vc = vColor.rgb; diffuseColor.rgb *= vc+.42*(1.-max(vc.r,max(vc.g,vc.b))); }\n#endif\ndiffuseColor.rgb *= .90+.20*vRnd;'); else if (tint) f = f.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= .90+.20*vRnd;');
    if (terrain) f = f.replace('#include <color_fragment>', '');
    swap('#include <normal_fragment_maps>', /* glsl */`vec3 sN = normalize(normal);\n#include <normal_fragment_maps>
      vec3 gN = (vec4(sN,0.)*viewMatrix).xyz, wN = (vec4(normal,0.)*viewMatrix).xyz; gRoom = inRoom(vWPos,gN); vec2 sh = shelter(vWPos+vec3(gN.x*.45,.35,gN.z*.45)); gVis = sh.y; gRough = ${rough.toFixed(2)}; gSpec = ${metal ? '.55' : '.04'}; gBack = ${leaf ? (leaf * .5).toFixed(2) : '0.'}; gWrap = ${leaf ? '.4' : snow ? '.32' : actor ? '.12' : '.05'};
      ${hasOrm ? 'vec3 orm = texture2D(tOrm, vMapUv).rgb; gAO = mix(1.,orm.r,.85); gRough = clamp(orm.g,.08,1.); gSpec = mix(.04,.6,orm.b);' : ''}
      ${terrain ? TERRAIN : ''}
      ${snow ? `gSnow = 1.; gRough = .9; diffuseColor.rgb *= ${SNOW_C}*1.12;` : ''}
      ${dust && !terrain && !snow && !glow ? /* glsl */`{ float n = vnoise(vWPos.xz*.9+vWPos.y*.6)*.6+vnoise(vWPos.xz*3.7+3.)*.28+vnoise(vWPos.zx*13.)*.12; ${actor ? 'float am = uBody*.9;' : 'float am = uSnow;'}
        float sw = smoothstep(.0,.34, gN.y*.92+wN.y*.12+n*.40-1.14+am*${leaf ? '.80' : '.72'})*sh.x*(1.-gRoom)*smoothstep(0.,.15,am)*${dust.toFixed(2)}; diffuseColor.rgb = mix(diffuseColor.rgb, ${SNOW_C}*(.90+.16*n), sw); normal = normalize(mix(normal,sN,sw*.75)); wN = (vec4(normal,0.)*viewMatrix).xyz; gSnow = sw; gRough = mix(gRough,.9,sw); gSpec = mix(gSpec,.04,sw); gWrap = mix(gWrap,.32,sw); gBack *= 1.-sw; }` : ''}`);
    swap('#include <lights_fragment_end>', AMBIENT(snow || terrain ? `reflectedLight.directSpecular += sparkle(vWPos,V)*gSnow*(reflectedLight.directDiffuse*2.4+lamp*.5+uSky*.25);` : ''));
    const em = glow ? /* glsl */`{ vec3 l0; float n0, n1; lampAt(vWPos,0.,l0,n0); lampAt(vWPos,1.,l0,n1); float on = smoothstep(.55,.85,max(n0,n1)); float fk = ${glow === 2 ? 'uFlick*(.85+.3*vnoise(vWPos.xz*9.+vec2(0.,uTime*3.)+vWPos.y*5.))' : '1.'}; vec3 V = normalize(cameraPosition-vWPos); float fc = .62+.38*abs(dot(normalize(wN),V)); outgoingLight = outgoingLight*.35 + diffuseColor.rgb*mix(${glow === 2 ? '.0' : '.05'},${glow === 2 ? '6.5' : '1.75'}*fk*mix(.42,1.,uNight),on)*fc; }`
      : shoji ? /* glsl */`{ vec3 l0; float n0; vec3 li = lampAt(vWPos-gN*.45, 1., l0, n0); outgoingLight += diffuseColor.rgb*(li*.10*(1.-gRoom) + uSky*.55*gRoom*(1.-uNight*.7)); }` : '';
    f = f.replace('#include <aomap_fragment>', ''); swap('#include <opaque_fragment>', FINISH(rim, em) + '\n#include <opaque_fragment>'); f = f.replace('#include <fog_fragment>', '');
    s.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => JSON.stringify(o) + !!mat.userData.orm; return mat;
}

// uvs: 1 m = .33 tile. Masks in vColor: path, snow depth, forest floor.
const TERRAIN = /* glsl */`
vec2 q = vWPos.xz; float dc = length(vWPos-cameraPosition), big = vnoise(q*.055)*.6+vnoise(q*.17+9.)*.4, mid = vnoise(q*.9)*.6+vnoise(q*2.7)*.4, slope = 1.-gN.y;
vec2 gx = dFdx(q), gy = dFdy(q); vec3 px = dFdx(vWPos), py = dFdy(vWPos);
#define TG(T,p,s,l) textureGrad(T, vec3((p)*(s),l), gx*(s), gy*(s))
float pM = smoothstep(.22,.55, vColor.r+(mid-.5)*.22), pv = smoothstep(.84,.95, vColor.r+(mid-.5)*.10), deep = vColor.g, wood = vColor.b, rM = smoothstep(.30,.50, slope+(big-.5)*.16);
float edge = smoothstep(uWater-.02,uWater+.30,vWPos.y+(mid-.5)*.14), cov = .92+.35*deep-.22*wood*mid;                    // how much snow lies here, 0..1
vec4 snC = TG(tGC,q,.21,0.), snC2 = TG(tGC,q.yx,.047,0.), snN = TG(tGN,q,.21,0.); vec3 base = vec3(.2), bN = vec3(.5,.5,1.); float bR = .9;
if (pM > 0. || rM > 0. || edge < 1. || cov*mix(.42,1.,sh.x)+(mid-.5)*.30 < .62) { base = TG(tGC,q,.30,2.).rgb; vec4 n = TG(tGN,q,.30,2.); bN = n.xyw; bR = n.z; }
if (pM > 0.) { vec4 c = TG(tGC,q,.27,1.), n = TG(tGN,q,.27,1.); base = mix(base,c.rgb*.92,pM); bN = mix(bN,n.xyw,pM); bR = mix(bR,n.z,pM); cov = mix(cov, .05+.36*uSnow+.55*(big-.5)+c.g*.12, pM); }
if (pv > 0.) { vec4 c = TG(tGC,q,.3333,4.), n = TG(tGN,q,.3333,4.); base = mix(base,c.rgb*(.82+.3*mid),pv); bN = mix(bN,n.xyw,pv); bR = mix(bR,n.z*.8,pv); cov = mix(cov, -.02+.30*uSnow+.62*(big-.5)+(1.-smoothstep(.45,.9,n.w))*(.06+.55*uSnow), pv); }
if (rM > 0.) { vec3 bw = pow(abs(gN), vec3(5.)); bw /= bw.x+bw.y+bw.z; float k = .13; vec3 p3 = vWPos*k, dx = px*k, dy = py*k; vec4 c = textureGrad(tGC,vec3(p3.zy,3.),dx.zy,dy.zy)*bw.x+textureGrad(tGC,vec3(p3.xz,3.),dx.xz,dy.xz)*bw.y+textureGrad(tGC,vec3(p3.xy,3.),dx.xy,dy.xy)*bw.z, n = textureGrad(tGN,vec3(p3.zy,3.),dx.zy,dy.zy)*bw.x+textureGrad(tGN,vec3(p3.xz,3.),dx.xz,dy.xz)*bw.y+textureGrad(tGN,vec3(p3.xy,3.),dx.xy,dy.xy)*bw.z; base = mix(base,c.rgb*(.75+.5*big),rM); bN = mix(bN,n.xyw,rM); bR = mix(bR,n.z,rM); cov -= smoothstep(.26,.62,slope+(c.g-.12)*.8+(n.w-.6)*.10)*1.1*(1.-.25*uSnow); }
cov *= mix(.42,1.,sh.x); float sM = smoothstep(.36,.62, cov+(mid-.5)*mix(.30,.16,pv))*edge; float wet = max((1.-edge)*.8, max(pv*uWet, pM*uWet*.35)*(1.-sM));
// pressed snow: footprints and trails
vec3 tr = vec3(0.); float pr = 0.; { vec2 td = abs(q-uTrail.xy)*uTrail.z*2.; float in1 = (1.-smoothstep(.85,.98,max(td.x,td.y)))*smoothstep(34.,22.,dc); if (in1 > 0.) { vec2 tu = q*uTrail.z; float e = uTrail.w; vec2 c = texture2D(tTrail,tu).rg; float l = dot(texture2D(tTrail,tu-vec2(e,0.)).rg,vec2(-1.,.55)), r = dot(texture2D(tTrail,tu+vec2(e,0.)).rg,vec2(-1.,.55)), d = dot(texture2D(tTrail,tu-vec2(0.,e)).rg,vec2(-1.,.55)), u = dot(texture2D(tTrail,tu+vec2(0.,e)).rg,vec2(-1.,.55)); pr = c.r*in1; tr = vec3(l-r,0.,d-u)*1.5*in1; } }
sM *= 1.-pr*pM*.6; vec3 snA = mix(snC.rgb, snC2.rgb, .5); snA = ${SNOW_C}*(.55+.45*snA/vec3(.77,.83,.90))*(.94+.10*big); snA *= mix(vec3(1.), vec3(.66,.74,.86), pr*.8); snA = mix(snA, snA*vec3(.80,.82,.84), wood*.45*mid);
base *= mix(1.,.62,wet); diffuseColor.rgb = mix(base*(.85+.3*big), snA, sM);
vec2 nxy = mix((bN.xy*2.-1.)*.9, (snN.xy*2.-1.)*.42, sM); vec2 un = vec2(0.); if (dc < 60. && sM > 0.) un = vec2(vnoise(q*.75+.6)-vnoise(q*.75-.6), vnoise(q.yx*.75+5.6)-vnoise(q.yx*.75+4.4))*.10*sM*smoothstep(60.,20.,dc);
wN = normalize(gN+vec3(nxy.x+un.x,0.,-nxy.y+un.y)+tr*sM); normal = normalize((viewMatrix*vec4(wN,0.)).xyz);
gAO = mix(bN.z*.5+.5, 1.-pr*.22, sM); gSnow = sM; gRough = mix(mix(bR,.16+.35*bR,wet), .92, sM); gWrap = .32*sM; gSpec = mix(.04,.06,wet);
`;

// ---- public API -----------------------------------------------------------------------------------------------------------------------------
const cache = new Map(); let a2c = true; export const setAlphaToCoverage = on => { a2c = on; for (const m of cache.values()) if (m.userData.o?.leaf) { m.alphaToCoverage = on; m.needsUpdate = true; } };
function build(src, name, { wind = false, actor = false }) {
  const col = !!src.vertexColors, own = /^(leaf_|skin_|cloth_|hair_|fur_)/.test(name) && !src.isStandIn, dbl = src.side === THREE.DoubleSide || src.isStandIn; let m; const base = { vertexColors: col, side: dbl ? THREE.DoubleSide : THREE.FrontSide };
  const L = (p, o) => patch(new THREE.MeshLambertMaterial({ ...base, ...p }), { wind, actor, rim: actor ? 1 : 0, col, ...o });
  if (name.startsWith('glow_')) return L({ color: new THREE.Color('#' + (GLOW[name] ?? 'ffb45c')) }, { glow: /fire/.test(name) ? 2 : 1, dust: 0, rad: .3 });
  if (name.startsWith('glass_')) return L({ color: src.color?.clone?.() ?? 0xaaccdd, transparent: true, opacity: Math.min(src.opacity ?? .3, .45), depthWrite: false }, { dust: 0, rough: .12 });
  if (own) { const maps = { map: src.map ?? null, normalMap: src.normalMap ?? null }; for (const t of [src.map, src.normalMap, src.roughnessMap]) if (t) t.anisotropy = aniso; const leaf = name.startsWith('leaf_');
    m = leaf ? L({ ...maps, side: THREE.DoubleSide, alphaTest: .42, alphaToCoverage: a2c, color: src.color?.clone() ?? 0xffffff }, { leaf: 1, rad: 1.0, dust: .9 }) : L({ ...maps, color: src.color?.clone() ?? 0xffffff, side: /hair|fur|cloth/.test(name) ? THREE.DoubleSide : base.side, alphaTest: src.alphaTest || (src.transparent ? .4 : 0) }, { rough: /skin/.test(name) ? .55 : .85, dust: /skin/.test(name) ? 0 : 1 });
    if (src.roughnessMap && src.map) m.userData.orm = src.roughnessMap; return m; }
  const pal = PAL[name], color = pal ? new THREE.Color('#' + pal) : src.color?.isColor ? src.color.clone() : new THREE.Color(0x8d8f94), metal = /^metal/.test(name) ? 1 : 0;
  m = L({ color, ...(pal ? {} : { map: src.map ?? null, normalMap: src.normalMap ?? null }) }, { lacquer: name === 'wood_red', snow: name === 'snow_cap', shoji: name === 'shoji', metal, rough: ROUGH[name] ?? .85, leaf: name === 'leaf_standin' ? .5 : 0, rad: name === 'leaf_standin' ? 1 : .5 });
  if (pal && !src.isStandIn && name !== 'leaf_standin') waiting.push(shared(name).then(t => { if (t.map) { m.map = t.map; m.color.set(0xffffff); if (t.normalMap) m.normalMap = t.normalMap; m.userData.orm = t.orm; m.needsUpdate = true; } }));
  return m;
}
/** glTF material (or a stand-in { name }) -> game material, chosen by its name. opts: { wind, name, skinned } */
export function gameMaterial(src, { name = src.name || 'plain', wind = false, skinned = false } = {}) {
  const sharedName = PAL[name] || GLOW[name], id = [sharedName ? name : src.uuid ?? name, +wind, +skinned, +!!src.vertexColors, +!!src.isStandIn, src.side ?? 9].join(); if (cache.has(id)) return cache.get(id);
  const m = build(src, name, { wind, actor: skinned }); m.name = name; cache.set(id, m); return m;
}
/** material of a character or prop that is not instanced */
export const actorMaterial = (src, opts) => gameMaterial(src, { ...opts, skinned: true });
export function terrainMaterial() { waiting.push(groundTextures()); const m = patch(new THREE.MeshLambertMaterial({ vertexColors: true }), { terrain: true, dust: 0, tint: false, clip: false }); m.vertexColors = true; m.name = 'terrain'; return m; }

// ---- three.js chunks: a calm, noise-free shadow filter for every material (ours and the built-in ones) -----------------------------------------
{ const k = 'shadowmap_pars_fragment', src = THREE.ShaderChunk[k], a = src.indexOf('vec2 texelSize = vec2( 1.0 ) / shadowMapSize;'), b = src.indexOf(') * 0.2;', a);
  if (a > 0 && b > 0) THREE.ShaderChunk[k] = src.slice(0, a) + /* glsl */`
    vec2 ts = vec2(1.)/shadowMapSize, uvs = shadowCoord.xy*shadowMapSize, bs = floor(uvs+.5), st = uvs+.5-bs; bs = (bs-.5)*ts;                                  // 5x5 tent, 9 bilinear taps
    vec3 uw = vec3(4.-3.*st.x, 7., 1.+3.*st.x), uo = vec3((3.-2.*st.x)/uw.x-2., (3.+st.x)/uw.y, st.x/uw.z+2.), vw = vec3(4.-3.*st.y, 7., 1.+3.*st.y), vo = vec3((3.-2.*st.y)/vw.x-2., (3.+st.y)/vw.y, st.y/vw.z+2.); shadow = 0.;
    for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) shadow += uw[i]*vw[j]*texture(shadowMap, vec3(bs+vec2(uo[i],vo[j])*ts*shadowRadius, shadowCoord.z));
    shadow /= 144.; vec2 fe = abs(shadowCoord.xy-.5); shadow = mix(shadow, 1., smoothstep(.44,.5,max(fe.x,fe.y)))` + src.slice(b + ') * 0.2'.length); else console.warn('[materials] shadow chunk not found'); }
