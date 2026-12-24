// The polished floor of the dojo, as asked from the render owner in docs/DOJO.md ("Needs from other owners"). NOT part of the game: tools/dojo-shot.mjs tries it in the page when SHINE=1.
// shine(text) = src/render/materials.js with the change; fill(G) = what src/render/lights.js would do after building its rooms and whenever a lamp or a door of the dojo changes.
export const GLSL = `
{ vec3 r = reflect(-V, normalize(mix(vec3(0.,1.,0.), lN, .30))), m = vec3(0.); float s = .06+gRough*.42, F = (.035+.62*pow(1.-saturate(V.y),3.5))*smoothstep(.62,.18,gRough);   // stronger at flat angles, gone on the dull boards along the walls
  for (int i = 0; i < 8; i++) { vec3 q = uMirL[i].xyz-vWPos; float w = uMirL[i].w, t = max(dot(q,r),0.), k = w*w+t*t*s*s*.25; q -= r*t; m += uMirC[i]*exp(-(dot(q.xz,q.xz)+q.y*q.y*.30)/k)*w/sqrt(k); }                          // lamps: soft, drawn out towards the eye
  for (int i = 0; i < 16; i++) { vec4 a = uMirA[i]; if (a.w <= 0.) continue; vec3 n = vec3(-a.z,0.,a.x), q = uMirB[i].xyz-vWPos; float d = dot(r,n), t = dot(q,n)/(abs(d) < 1e-3 ? 1e-3 : d); if (t < 0.) continue; q = r*t-q; float b = .06+t*s*.55; vec2 e = (vec2(a.y,uMirB[i].w)-abs(vec2(dot(q,vec3(a.x,0.,a.z)),q.y)))/b;
    m += (a.w > 9. ? vec3(1.,.52,.17)*uLampK.y*(a.w-10.) : uSky*a.w)*smoothstep(-1.,1.,e.x)*smoothstep(-1.6,1.,e.y); }                                                                                                       // openings, paper and the lit wall of the kamiza
  reflectedLight.indirectSpecular += m*F*gAO; }`;
export function shine(t) {
  const put = (a, b) => { if (!t.includes(a)) throw new Error('dojo-shine: missing ' + a); t = t.replace(a, () => b); };
  put("ice = false, name = '' } = o;", "ice = false, name = '', gloss = false } = o;");
  put('uMet: v(metal),', 'uMet: v(metal), ...(gloss ? MIRROR : {}),');
  put("two, cls, ice]);", 'two, cls, ice, gloss]);');
  put("cls: name.split('_')[0] }", "cls: name.split('_')[0], gloss: name === 'skin_dojo_floor' }");
  put("${terrain ? STREAK : ''}` : ''));", "${terrain ? STREAK : ''}` : gloss ? MIRROR_GLSL : ''));");
  put("const AMBIENT =", `const many = (n, f) => ({ value: Array.from({ length: n }, f) });
/** what a polished floor mirrors: lamps (xyz, radius; colour) and upright rectangles (centre, half height; direction x, half width, direction z, strength). Filled for the dojo by lights.js */
export const MIRROR = globalThis.__mirror = { uMirL: many(8, () => new THREE.Vector4(0, -99, 0, .1)), uMirC: many(8, () => new THREE.Vector3()), uMirB: many(16, () => new THREE.Vector4()), uMirA: many(16, () => new THREE.Vector4()) };
const MIRROR_GLSL = \`${GLSL}\`;
const AMBIENT =`);
  put("${hasOrm ? 'uniform sampler2D tOrm;' : ''}", "${hasOrm ? 'uniform sampler2D tOrm;' : ''}${gloss ? 'uniform vec4 uMirL[8], uMirB[16], uMirA[16]; uniform vec3 uMirC[8];' : ''}");
  return t;
}
/** runs in the page (self-contained) */
export function fill(G) {
  const M = globalThis.__mirror, W = G.world, o = W.objects.find(o => o.name === 'dojo_a'); if (!M || !o) return 'no dojo'; const V = o.pos.constructor, at = (x, y, z) => new V(x, z, -y).applyMatrix4(o.matrix), dir = (x, y) => new V(x, 0, -y).transformDirection(o.matrix);      // plan of docs/DOJO.md -> world
  const L = W.lamps.filter(l => l.obj === o && W.roomAt(l.pos)).slice(0, 8); M.uMirC.value.forEach((c, i) => c.setScalar(0)); L.forEach((l, i) => { M.uMirL.value[i].set(l.pos.x, l.pos.y, l.pos.z, l.pos.y < o.pos.y + 2 ? .20 : .26); if (l.on) M.uMirC.value[i].set(1, .575, .235).multiplyScalar(2.6 * l.power); });
  let n = 0; const add = (x, y, z, hw, hh, ax, ay, k) => { const c = at(x, y, z), d = dir(ax, ay); M.uMirB.value[n].set(c.x, c.y, c.z, hh); M.uMirA.value[n++].set(d.x, hw, d.z, k); };
  const door = i => o.doors.find(d => d.name === 'door_' + i)?.open ?? 0, bay = (x, y, ax, ay, a) => add(x, y, a > .5 ? 1.94 : 2.35, 1.35, a > .5 ? 1.15 : .75, ax, ay, a > .5 ? 1. : .4);
  bay(0, -6.1, 1, 0, door(1)); bay(-3, -6.1, 1, 0, door(3) * .4); bay(3, -6.1, 1, 0, door(4) * .4); bay(-7.6, 0, 0, 1, door(5)); bay(-7.6, -3, 0, 1, door(7) * .4); bay(-7.6, 3, 0, 1, door(8) * .4);
  for (const [x, y, ax, ay] of [[-6, -6, 1, 0], [6, -6, 1, 0], [-6, 6, 1, 0], [-3.6, 6, 1, 0], [3.6, 6, 1, 0], [6, 6, 1, 0], [7.5, -3, 0, 1], [7.5, 3, 0, 1]]) add(x, y, 2.38, x * x < 16 ? .9 : 1.3, .8, ax, ay, .38);      // lattice windows: half of the light
  add(0, 5.9, 2.4, 2.5, 1.3, 1, 0, 10 + .09 * (L.some(l => l.on) ? 1 : 0)); for (; n < 16; n++) M.uMirA.value[n].w = 0; return n;
}
