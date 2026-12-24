// The opening picture: an ink and woodblock print that paints itself while the game loads, then opens onto the live scene.
// Runs in a worker with an OffscreenCanvas (the page may be blocked by loading), or in the page when that is missing. No dependency.
// Lengths are in picture heights: y goes from 0 (top) to 1 (bottom), x from 0 to W = width / height.
// Nothing here is a photograph or a borrowed drawing: mountains, sky and water are a small shader, the rest is drawn stroke by stroke below.
(function (root) {
'use strict';
const TAU = Math.PI * 2, cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const seeded = s => { s = (s * 2654435761 >>> 0) % 2147483646 + 1; return () => (s = s * 16807 % 2147483647) / 2147483647; };
const wave = seed => { const r = seeded(seed), k = Array.from({ length: 256 }, r); return x => { const i = Math.floor(x), f = x - i, t = f * f * (3 - 2 * f); return mix(k[i & 255], k[(i + 1) & 255], t); }; };
const SUMI = '#1b2331', RED = '#bf3120', RED_D = '#8e2118', SNOW = '#f5f2ea', SHADE = '#a9bccd', CREAM = '#e8dcc0';
// real progress k of the loader -> share of the picture; the table follows the measured time of each step, so that the brush moves evenly
const STEPS = [[0, 0], [.02, .06], [.085, .09], [.17, .15], [.24, .21], [.42, .3], [.6, .38], [.68, .44], [.807, .5], [.98, .72], [1, .965]];
const SLOW = [0, .06, .09, .15, .23, .41, .60, .63, .67, .80, .965];   // the same steps when the network is slow: most of the picture is then painted by the download itself
const hour = (i, z) => mix(STEPS[i][1], SLOW[i], z), share = (k, z = 0) => { for (let i = 1; i < STEPS.length; i++) if (k <= STEPS[i][0]) return mix(hour(i - 1, z), hour(i, z), (k - STEPS[i - 1][0]) / (STEPS[i][0] - STEPS[i - 1][0])); return .965; }, after = (k, z = 0) => { const i = STEPS.findIndex(q => q[0] > k + 1e-4); return i < 0 ? .965 : mix(hour(i, z), .965, k > .9 ? z : 0); };

// ------------------------------------------------------------------ shaders
const HEAD = `#version 300 es
precision highp float; precision highp int;
uniform float W, T; uniform sampler2D N;
float n2(vec2 p){ return texture(N, p / 256.).r; }
float fbm(vec2 p){ return n2(p) * .5 + n2(p * 2.03 + 17.) * .27 + n2(p * 4.1 + 41.) * .15 + n2(p * 8.3 + 5.) * .08; }`;
const ART = HEAD + `
in vec2 p; out vec4 o; uniform int mode; uniform float VX; uniform vec2 keep;
const vec3 PAPER = vec3(.915,.885,.82), WHITE = vec3(.962,.95,.918), PALE = vec3(.70,.765,.82), BLUE = vec3(.40,.51,.635), INDIGO = vec3(.165,.262,.42), DEEP = vec3(.09,.15,.265), PEACH = vec3(.925,.79,.68);
float cut(float a, float x){ return smoothstep(a - .018, a + .018, x); }
vec4 over(vec4 a, vec4 b){ return a + b * (1. - a.a); }
// the great volcano: a concave cone, gullies that fan out from its mouth
float coneY(float x){ float d = abs(x - VX), r = .150 + .012 * n2(vec2(x * 90., 3.)); return max(r + .46 * (1. - exp(-max(0., d - .03) * 1.75)) + .006 * (n2(vec2(x * 60., 9.)) - .5), r); }
vec4 cone(vec2 q){ float y = coneY(q.x), d = q.y - y; float in_ = smoothstep(-.0012, .0012, d); if (in_ <= 0.) return vec4(0.);
  float h = q.y - .10, a = (q.x - VX) / h, w = fbm(vec2(a * 7. + 40., q.y * 9.)), g = abs(2. * fbm(vec2(a * 15. + w * 2.5, q.y * 5. + 7.)) - 1.), side = a * .34 + (w - .5) * .75;
  vec3 c = WHITE; c = mix(c, PALE, cut(.20, side) * .8); float rib = cut(.10 + .25 * (1. - smoothstep(.0, .3, d)) * .4, .30 - g + side * .22 - .12 * (1. - smoothstep(.02, .22, d))); c = mix(c, BLUE, rib * smoothstep(.0, .5, side + .42) * .92);
  c = mix(c, INDIGO, cut(.30, .34 - g * 1.6 + side * .28) * smoothstep(.02, .16, d) * .8); c = mix(c, INDIGO, (1. - smoothstep(.0012, .0036, d)) * .75);
  float fade = 1. - smoothstep(.40, .545, q.y + .05 * (fbm(q * vec2(4., 9.)) - .5)); return vec4(c, 1.) * in_ * fade; }
// needles of rock, as they stand around the lake in the game: x (from the middle), top, half width at the foot
const vec4 PK[9] = vec4[9](vec4(-1.62,.12,.20,1.), vec4(-.93,.13,.17,2.), vec4(-1.22,.25,.15,3.), vec4(-.285,.20,.085,4.), vec4(.075,.262,.10,5.), vec4(.232,.27,.085,6.), vec4(.52,.255,.12,7.), vec4(.83,.075,.20,8.), vec4(1.5,.10,.24,9.));
vec4 rocks(vec2 q){ vec4 acc = vec4(0.); float X = q.x - W * .5;
  for (int i = 0; i < 9; i++) { vec4 k = PK[(i * 4) % 9]; float u = (X - k.x) / k.z, wob = (fbm(vec2(q.y * 26., k.w * 13.)) - .5) * .30, t = (q.y - k.y) / (.56 - k.y); if (abs(u) > 2.2 || (k.x + W * .5 > keep.x - k.z * .7 && k.x + W * .5 < keep.y + k.z * .7)) continue;
    float half_ = (.05 + .66 * pow(max(t, 0.), .78) + .22 * smoothstep(.16, .24, t + (u > 0. ? .05 : -.09) + .03 * sin(k.w * 7.)) + .55 * smoothstep(.45, 1., t)) * (1. + (n2(vec2(q.y * 60., k.w * 31.)) - .5) * .34), e = half_ - abs(u + wob * smoothstep(0., .25, t) * .55); float in_ = smoothstep(0., .025, e) * step(0., t); if (in_ <= 0.) continue;
    float a = (u + wob * .5) / max(half_, .05), w = fbm(vec2(u * 9. + k.w * 7., q.y * 16.)), f = fbm(vec2(u * 26. + w * 4., q.y * 11. + k.w)), lit = a * .62 + (w - .5) * 1.5;
    vec3 c = mix(WHITE, PALE, cut(-.24, lit)); c = mix(c, BLUE, cut(.0, lit + (f - .5) * .9)); c = mix(c, INDIGO, cut(.21, lit + (f - .5) * 1.4) * .92); c = mix(c, WHITE, cut(.66, f + .12 * (1. - t)) * .95);
    c = mix(c, INDIGO, (1. - smoothstep(.012, .06, e)) * .8 * n2(vec2(q.y * 90., k.w)) * 1.4); float fade = 1. - smoothstep(.38, .55, q.y + .07 * (fbm(q * vec2(5., 12.)) - .5)); c = mix(c, mix(BLUE, PALE, .6), k.z < .13 ? .30 : .10); acc = over(acc, vec4(c, 1.) * in_ * fade); }
  return acc; }
vec4 range(vec2 q){ float X = q.x * 3.1 + 11., r = .455 - .10 * (1. - abs(2. * fbm(vec2(X, 2.)) - 1.)) - .03 * n2(vec2(X * 9., 5.)), d = q.y - r; vec3 c = mix(BLUE, PALE, .55 + .4 * cut(.5, fbm(vec2(X * 5. - d * 22., d * 20.)))); return vec4(c, 1.) * smoothstep(-.001, .002, d) * .62 * (1. - smoothstep(.05, .13, d)); }
vec4 sky(vec2 q){ float n = fbm(q * vec2(1.4, 3.2) + 3.), left = 1. - smoothstep(.30, .95, q.x), y = q.y + (n - .5) * .16; float grain = (n2(vec2(q.x * 3., q.y * 330.)) - .5) * .5 + (n2(vec2(q.x * 9. + 60., q.y * 150. + n * 9.)) - .5) * .5;
  float top = (1. - smoothstep(-.10, mix(.36, .17, left), y)) * mix(1., .82, left), mid = (1. - smoothstep(.10, .60, y)) * mix(.86, .42, left);
  vec3 c = mix(PAPER, mix(BLUE, PALE, .25), cl_(mid)); c = mix(c, INDIGO, cl_(top * (1. + grain * .22))); c = mix(c, PEACH, smoothstep(.28, .48, y) * .8); c += grain * .028 * (mid + top); return vec4(c, 1.) * (1. - smoothstep(.50, .592, q.y + (n - .5) * .05)); }
void main(){
  if (mode == 0) o = sky(p); else if (mode == 1) o = over(cone(p), range(p)); else if (mode == 2) o = rocks(p);
  else { float d = p.y - .562, z = 1. / (d * 6. + .14), rip = fbm(vec2(p.x * 5. * z * .35 + 9., d * 260. / (1. + d * 9.))), rip2 = n2(vec2(p.x * 11. + 3., d * 420. / (1. + d * 7.)));
    vec2 q = vec2(p.x + (rip - .5) * (.012 + d * .12), .562 - d * 1.28); float g = (rip2 - .5); vec3 c = mix(mix(PALE, BLUE, .55), INDIGO, smoothstep(.0, .24, d + (rip - .5) * .06)); c = mix(c, DEEP, smoothstep(.15, .5, d) * .7);
    vec4 r = over(rocks(q), cone(q)); c = mix(c, mix(r.rgb / max(r.a, .01), BLUE, .42), r.a * .62 * (1. - smoothstep(.10, .36, d))); c = mix(c, WHITE, cut(.715, rip2 * .72 + rip * .36) * .42 * (1. - smoothstep(.0, .30, d) * .6)); c = mix(c, DEEP, cut(.70, 1. - rip * .62 - rip2 * .42) * .28); o = vec4(c, 1.) * smoothstep(.0, .003, d); }
}`.replace(/cl_\(/g, 'clamp01(').replace('float cut(', 'float clamp01(float x){ return clamp(x, 0., 1.); }\nfloat cut(');
const QUAD = `#version 300 es
in vec2 a; uniform vec4 R, V; uniform float W; out vec2 uv, p, s;   // R = place in the picture, V = shift x, y, zoom, unused; the zoom is around the gate
uniform vec2 C; void main(){ uv = a; p = R.xy + a * R.zw; s = (p - C) * V.z + C + V.xy; gl_Position = vec4(s.x / W * 2. - 1., 1. - s.y * 2., 0., 1.); }`;
const LAYER = HEAD + `
in vec2 uv, p, s; out vec4 o; uniform sampler2D A, O; uniform float k, soft, wet, fade, wob; uniform vec2 cs; uniform vec4 cell; uniform vec4 tint; uniform int kind;
void main(){ vec2 q = cell.xy + uv * cell.zw; if (wob > 0.) q.x += (n2(vec2(p.x * 9. + T * .7, p.y * 190. - T * 1.1)) - .5) * wob * smoothstep(.0, .3, uv.y);
  if (kind == 0) q += (vec2(n2(p * 120.), n2(p * 120. + 77.)) - .5) * .0013 / cs; vec4 c = texture(A, q); if (kind == 1) c = tint * c.a;
  // the brush: every point has its hour in O; the noise makes the edge bleed into the paper
  float t = texture(O, uv).r, b = (fbm(p * 34.) - .5) * .9 + (fbm(p * 7. + 60.) - .5) * 1.5, e = k * (1. + 2. * soft) - soft - t - b * soft * .95, m = kind == 2 ? 1. : smoothstep(-soft * .12, soft * .16, e);
  float gr = (n2(vec2(p.x * 7. + p.y * 3., p.y * 300.)) - .5) * .55 + (n2(p * 210.) - .5) * .7 + (fbm(p * 15. + 30.) - .5) * .6; if (kind != 1) { float lum = c.a > .01 ? min(c.r, c.b) / c.a : 1.; c.rgb *= 1. + gr * mix(.15, .022, smoothstep(.35, .88, lum)) * (kind == 2 ? .5 : 1.); }
  float rim = wet * (1. - smoothstep(0., soft * .75, e)) * step(k, .999); c.rgb *= 1. - rim * .30; o = c * m * fade; }`;
const MIST = HEAD + `
in vec2 uv, p, s; out vec4 o; uniform float k; uniform vec2 band; uniform vec3 tone; uniform float side;
void main(){ float y = (p.y - band.x) / band.y, n = fbm(vec2(p.x * 2.1 + T * .012, p.y * 9.)) + .45 * (fbm(vec2(p.x * 5. - T * .02, p.y * 22. + 9.)) - .5), a = (1. - smoothstep(.15, 1., abs(y) + (.5 - n) * 1.5)) * k * (side > 0. ? 1. - smoothstep(side - .22, side + .26, p.x + (n - .5) * .4) : 1.); o = vec4(tone, 1.) * a; }`;
const PAPER = HEAD + `
in vec2 uv, p, s; out vec4 o; uniform sampler2D A; uniform int kind; uniform float k; uniform vec2 C; uniform vec4 B;
float hole(){ float d = length((s - C) * vec2(.72, 1.)) + (fbm(s * 5.) - .5) * .62 + (fbm(s * 23.) - .5) * .16; return k * (max(W, 1.) * .80 + .75) - .30 - d; }
// the corner of the title and the menu: the ink leaves it first, and nothing near passes over it
float corner(){ vec2 a = vec2(B.x + B.z * .5, B.y), q = s - vec2(a.x, clamp(s.y, a.y, a.y + B.w)); if (q.x < 0.) q.x *= .3; return mix(-.30, .285, k) - length(q) + (fbm(s * 5.) - .5) * .22 + (fbm(s * 23.) - .5) * .10; }
void main(){ if (kind == 0) o = vec4(.915, .888, .826, 1.); else if (kind == 1) { float f = texture(A, s * 1.9).r, g = n2(s * 420.) - .5, v = length((s / vec2(W, 1.) - .5) * vec2(1., .9)); o = vec4(vec3(f) * (1. + g * .035) * (1. - .13 * smoothstep(.42, .78, v) * k), 1.); }
  else if (kind == 2) o = vec4(vec3(0.), 1. - smoothstep(-.012, .05, hole()));                               // the hole
  else if (kind == 4) o = vec4(vec3(0.), 1. - smoothstep(-.05, .07, corner()));
  else { float h = kind == 5 ? corner() : hole(); o = vec4(.10, .165, .29, 1.) * smoothstep(-.17, .0, h) * .72 * step(.001, k); } }`;   // the ink that gathers on its edge
const FLAKE_V = `#version 300 es
in vec4 a; uniform float W, T, px, wind; uniform vec4 D; out float al; out float z;   // D = size, speed, sway, alpha
void main(){ z = a.z; float v = D.y * (.7 + .6 * a.z), y = fract(a.y + T * v) * 1.14 - .07, x = fract(a.x - T * v * wind * (.6 + .5 * a.w) / W + .5 * a.w) * (W + .2) - .1 + sin(T * (.5 + a.w) + a.z * 40.) * D.z; al = D.w * (.55 + .45 * a.w); gl_Position = vec4(x / W * 2. - 1., 1. - y * 2., 0., 1.); gl_PointSize = max(2.2, D.x * (.55 + .9 * a.w * a.w) * px); }`;
const FLAKE_F = `#version 300 es
precision highp float; in float al, z; out vec4 o; uniform float blur, K; void main(){ vec2 q = gl_PointCoord * 2. - 1.; float an = atan(q.y, q.x), d = length(q) * (1. + .05 * sin(an * 3. + z * 60.) + .04 * sin(an * 5. + z * 90.)), m = 1. - smoothstep(.92 - blur, .96, d); vec3 c = mix(vec3(.985, .98, .96), vec3(.60, .69, .79), smoothstep(.35, .95, d) * .75 * (1. - blur)); o = vec4(c, 1.) * m * al * K; }`;
const STEP_V = `#version 300 es
in vec4 a; uniform float W, px, k, dy; uniform vec4 V; uniform vec2 C; out float on; out float dir;
void main(){ vec2 s = (a.xy - C) * V.z + C + V.xy; on = step(a.z, k); dir = a.w; gl_Position = vec4(s.x / W * 2. - 1., 1. - s.y * 2., 0., 1.); gl_PointSize = .0225 * px * (.62 + (a.y + dy - .78) * 2.4) * V.z; }`;
const STEP_F = `#version 300 es
precision highp float; in float on, dir; out vec4 o; uniform float fade; void main(){ if (on < .5) discard; vec2 q = gl_PointCoord * 2. - 1.; float c = cos(dir), s = sin(dir); q = vec2(c * q.x + s * q.y, (-s * q.x + c * q.y) * 2.5); float d = length(q * vec2(1.15, 1.)); float lip = smoothstep(1.02, .92, length((q + vec2(0., -.34)) * vec2(1.05, 1.))) * .95, in_ = smoothstep(.92, .74, d); vec4 col = vec4(.985, .98, .965, 1.) * lip; col = mix(col, vec4(mix(vec3(.36, .46, .58), vec3(.56, .65, .75), smoothstep(-.7, .8, q.y)), 1.), in_); o = col * fade; }`;

// ------------------------------------------------------------------ the brush, on a 2D canvas
function stroke(g, pts, w, r, load = t => Math.min(1, t * 5 + .3) * Math.min(1, (1 - t) * 3 + .1)) {
  const n = pts.length, L = [], Q = []; for (let i = 0; i < n; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, q = w * .5 * load(i / (n - 1)) * (.82 + r() * .36); L.push([pts[i][0] - dy / l * q, pts[i][1] + dx / l * q]); Q.push([pts[i][0] + dy / l * q, pts[i][1] - dx / l * q]); }
  g.beginPath(); smooth(g, L.concat(Q.reverse())); g.fill();
}
function smooth(g, P) { const n = P.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; g.moveTo(...m(P[n - 1], P[0])); for (let i = 0; i < n; i++) g.quadraticCurveTo(...P[i], ...m(P[i], P[(i + 1) % n])); g.closePath(); }
const curve = (a, b, c, d, n = 14) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, u = 1 - t; return [u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0], u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1]]; });
const shape = (g, col, ...p) => { g.fillStyle = col; g.beginPath(); g.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]); g.closePath(); g.fill(); };
const down = (g, y0, y1, ...st) => { const d = g.createLinearGradient(0, y0, 0, y1); st.forEach((c, i) => d.addColorStop(i / (st.length - 1), c)); return d; };

/** a conifer under snow; h = height, tone 0 far .. 1 near. Four habits: 0 cedar, 1 old and broad, with drooping arms, 2 ragged, arms missing and top broken, 3 spire */
function cedar(g, x, y, h, tone, r, kind = 0, lean = 0) {
  const col = `rgb(${mix(126, 40, tone)},${mix(148, 62, tone)},${mix(172, 88, tone)})`, sn = `rgb(${mix(226, 243, tone)},${mix(230, 241, tone)},${mix(232, 234, tone)})`, [wide, fall, miss, dens, top] = [[.20, .075, .06, 30, 1.02], [.27, .135, .10, 24, .93], [.21, .10, .30, 27, .88], [.115, .085, .04, 40, 1.10]][kind], n = 5 + Math.round(h * dens);
  g.save(); g.translate(x, y); g.rotate(lean); g.fillStyle = col; g.fillRect(-h * .013, -h * .22, h * .026, h * .23); g.beginPath(); g.moveTo(kind === 2 ? h * .02 : 0, -h * top); g.lineTo(h * wide * .42, -h * .12); g.quadraticCurveTo(0, -h * .07, -h * wide * .42, -h * .12); g.fill();   // the dark heart that holds the arms together
  for (let i = n; i >= 1; i--) for (const s of r() > .5 ? [-1, 1] : [1, -1]) { if (r() < miss && i < n) continue; const t = cl((i + (r() - .5) * .9) / n, .04, 1), yy = -h * (top - .02 - t * (top - .13)), e = h * (.025 + wide * Math.pow(t, kind === 1 ? .6 : .85)) * (.62 + r() * .62), dr = h * fall * (.75 + r() * .5), th = h * (.030 + .028 * r());
    g.fillStyle = col; g.beginPath(); g.moveTo(-s * e * .1, yy - th); g.quadraticCurveTo(s * e * .5, yy - th * .4, s * e, yy + dr * .62); g.quadraticCurveTo(s * e * .75, yy + dr * .5 + th * .5, s * e * .5, yy + dr * .25 + th); g.quadraticCurveTo(s * e * .2, yy + th * .8, -s * e * .1, yy + th * 1.1); g.fill(); if (r() < .12) continue;
    const a = r() * .25, b = .7 + r() * .28; g.fillStyle = sn; g.beginPath(); g.moveTo(s * e * a, yy - th * .95); g.quadraticCurveTo(s * e * .55, yy - th * .35, s * e * b, yy + dr * .62 * b * b); g.quadraticCurveTo(s * e * .5, yy + dr * .16 + th * .25, s * e * a, yy + th * (r() * .3 - .1)); g.fill(); }
  g.restore();
}
/** trees in groups with air between them, tall ones beside small ones; some leaning, some half lost in the mist */
function grove(g, x0, x1, r, at, gap, mist) {
  for (let x = x0; x < x1; x += gap * (.35 + r() * 1.5)) { const n = 1 + Math.floor(r() * 4.4); for (let i = 0; i < n; i++) { const q = at(x); x += gap * (.13 + r() * .20); if (!q) continue; const [y, h, tone] = q, far = r() < mist, H = h * (i === 1 ? 1.25 : .62 + r() * .5); g.globalAlpha = far ? .38 + r() * .3 : 1; cedar(g, x, y, H, tone, r, Math.floor(r() * 4), r() < .3 ? (r() - .5) * .17 : (r() - .5) * .04); } }
  g.globalAlpha = 1;
}
/** roof with raised corners and its snow */
function roof(g, x, y, w, h, ridge, col, sn = SNOW) { g.fillStyle = col; g.beginPath(); g.moveTo(x - w, y); g.quadraticCurveTo(x - w * .62, y - h * .18, x - ridge, y - h); g.lineTo(x + ridge, y - h); g.quadraticCurveTo(x + w * .62, y - h * .18, x + w, y); g.quadraticCurveTo(x, y + h * .22, x - w, y); g.fill(); g.fillStyle = sn; g.beginPath(); g.moveTo(x - w * .96, y - h * .06); g.quadraticCurveTo(x - w * .62, y - h * .28, x - ridge * 1.04, y - h * 1.1); g.lineTo(x + ridge * 1.04, y - h * 1.1); g.quadraticCurveTo(x + w * .62, y - h * .28, x + w * .96, y - h * .06); g.quadraticCurveTo(x, y + h * .06, x - w * .96, y - h * .06); g.fill(); }

const DRAW = {
  // the far shore: two rows of cedars, a few roofs and the pagoda
  shore(g, L) {
    const r = seeded(5), W = L.W, m = W / 2, y = .564; grove(g, -.1, W + .1, r, x => [y - .006, .030 + r() * r() * .085 + .035 * ss(.5, 1.3, Math.abs(x - m)), .10 + r() * .14], .050, .55);
    const px = m + .16; for (let i = 0, yy = y - .02, w = .034; i < 5; i++, yy -= .021, w *= .87) { g.fillStyle = '#a4574c'; g.fillRect(px - w * .55, yy - .012, w * 1.1, .014); roof(g, px, yy - .010, w, .012, w * .3, '#5c6f87', '#eef0ee'); } g.strokeStyle = '#5c6f87'; g.lineWidth = .002; g.beginPath(); g.moveTo(px, y - .13); g.lineTo(px, y - .165); g.stroke();
    for (const [dx, w, s] of [[-.03, .034, 0], [.045, .04, .004], [.115, .036, 0], [.215, .042, .003], [.285, .03, 0]]) { const x = m + dx; g.fillStyle = '#8b98a5'; g.fillRect(x - w * .78, y - .024 - s, w * 1.56, .024); g.fillStyle = '#f0c27e'; if (dx > 0) g.fillRect(x - w * .2, y - .018 - s, w * .22, .009); roof(g, x, y - .020 - s, w, .021, w * .58, '#50647d'); }
    grove(g, -.1, W + .1, r, x => Math.abs(x - m - .13) < .2 ? null : [y, .050 + r() * r() * .11 + .06 * ss(.45, 1.2, Math.abs(x - m)), .48 + r() * .26], .125, .25);
    g.fillStyle = SNOW; g.beginPath(); g.moveTo(-.2, .575); const f = wave(8); for (let x = -.2; x <= W + .2; x += .02) g.lineTo(x, y - .006 + f(x * 9) * .006); g.lineTo(W + .2, .568); for (let x = W + .2; x >= -.2; x -= .02) g.lineTo(x, .5665 + f(x * 14 + 50) * .004); g.fill();
  },
  // the pavilion on its island, where it stands in the game
  pavilion(g, L) {
    g.translate(L.px, L.py); g.scale(L.ps, L.ps); g.translate(-L.px, -.604);
    const X = L.px, r = seeded(9), hall = (up) => { const f = y => up ? y : .604 + (.604 - y) * .92, F = (c, ...p) => shape(g, c, ...p.map((v, i) => i % 2 ? f(v) : X + v));
      F('#2a2f3b', -.125, .465, .125, .465, .118, .548, -.118, .548); F('#e9a955', -.10, .492, .10, .492, .10, .515, -.10, .515); for (const x of [-.066, 0, .062]) F('#ffe0a0', x - .008, .49, x + .008, .49, x + .008, .508, x - .008, .508); F('#2a2f3b', -.125, .516, .125, .516, .12, .55, -.12, .55);
      for (const x of [-.118, -.072, -.024, .024, .072, .118]) { F(RED, x - .0056, .466, x + .0056, .466, x + .0056, .55, x - .0056, .55); F(RED_D, x + .002, .466, x + .0056, .466, x + .0056, .55, x + .002, .55); }
      F('#27394a', -.152, .458, .152, .458, .128, .474, -.128, .474); F('#3f6a66', -.146, .461, .146, .461, .139, .465, -.139, .465); F(RED, -.132, .474, .132, .474, .130, .479, -.130, .479);
      F(RED, -.137, .53, .137, .53, .137, .535, -.137, .535); F(RED, -.137, .543, .137, .543, .137, .56, -.137, .56); F(RED_D, -.137, .554, .137, .554, .137, .562, -.137, .562); for (let x = -.13; x < .136; x += .0186) F(RED, x - .002, .53, x + .002, .53, x + .002, .55, x - .002, .55); F('#59626c', -.15, .562, .15, .562, .156, .574, -.156, .574); F(SNOW, -.153, .559, .153, .559, .156, .566, -.156, .566); };
    const cap = up => { g.save(); if (!up) { g.translate(0, .604); g.scale(1, -.92); g.translate(0, -.604); } g.fillStyle = '#33455c'; g.beginPath(); g.moveTo(X - .186, .462); g.quadraticCurveTo(X - .1, .466, X, .467); g.quadraticCurveTo(X + .1, .466, X + .186, .462); g.lineTo(X + .15, .448); g.lineTo(X - .15, .448); g.fill();
      g.fillStyle = up ? SNOW : '#c9d3da'; g.beginPath(); g.moveTo(X - .184, .4595); g.bezierCurveTo(X - .11, .446, X - .035, .418, X - .010, .379); g.lineTo(X + .010, .379); g.bezierCurveTo(X + .035, .418, X + .11, .446, X + .184, .4595); g.quadraticCurveTo(X + .09, .462, X, .4625); g.quadraticCurveTo(X - .09, .462, X - .184, .4595); g.fill();
      g.fillStyle = SHADE; g.globalAlpha *= .85; g.beginPath(); g.moveTo(X + .003, .38); g.bezierCurveTo(X + .02, .42, X + .045, .445, X + .062, .462); g.quadraticCurveTo(X + .13, .461, X + .184, .4595); g.bezierCurveTo(X + .11, .446, X + .035, .418, X + .010, .379); g.fill(); g.globalAlpha /= .85; g.strokeStyle = '#8fa3b8'; g.lineWidth = .0011; for (const e of [-.125, -.062]) { g.beginPath(); g.moveTo(X + e * .06, .384); g.quadraticCurveTo(X + e * .42, .435, X + e, .4605); g.stroke(); }
      g.fillStyle = '#33455c'; for (const [yy, w, h] of [[.379, .010, .008], [.371, .006, .006], [.365, .0085, .006], [.359, .0045, .006], [.353, .006, .005]]) { g.beginPath(); g.ellipse(X, yy, w, h, 0, 0, TAU); g.fill(); } g.fillRect(X - .0012, .336, .0024, .016); g.fillStyle = SNOW; g.beginPath(); g.ellipse(X - .002, .361, .006, .0026, 0, 0, TAU); g.fill(); g.restore(); };
    g.save(); g.globalAlpha = .5; hall(false); cap(false); g.restore();
    // broken by the ripples
    g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 90; i++) { const y = .652 + Math.pow(r(), 1.2) * .20, w = .05 + r() * .20; g.globalAlpha = .35 + r() * .6; g.fillStyle = '#000'; g.beginPath(); g.ellipse(X + (r() - .5) * .42, y, w, .0011 + (y - .64) * .013 * r(), 0, 0, TAU); g.fill(); } g.fillStyle = down(g, .70, .86, 'rgba(0,0,0,0)', 'rgba(0,0,0,1)'); g.globalAlpha = 1; g.fillRect(X - .5, .70, 1, .2); g.globalCompositeOperation = 'source-over';
    const f = wave(3), isle = (dy, col, n = .006) => { g.fillStyle = col; g.beginPath(); const P = []; for (let i = 0; i < 40; i++) { const a = i / 40 * TAU, y = Math.sin(a); P.push([X + .045 + Math.cos(a) * .435 * (1 + (f(i * .7) - .5) * .05), .606 + dy + y * (y < 0 ? .034 : .030) + (f(i * 1.3 + 40) - .5) * n]); } smooth(g, P); g.fill(); };
    isle(.0105, 'rgba(27,40,64,.75)'); isle(.006, '#7f95ab'); isle(0, SNOW, .004); g.save(); isle(0, 'rgba(0,0,0,0)', .004); g.clip(); g.fillStyle = down(g, .604, .64, 'rgba(160,180,200,0)', 'rgba(150,172,195,.75)'); g.fillRect(X - .5, .60, 1.1, .05); g.fillStyle = 'rgba(140,163,188,.45)'; for (const [x, y, w, h] of [[.02, .583, .17, .009], [-.24, .603, .10, .006], [.30, .600, .12, .007], [.12, .622, .18, .006]]) { g.beginPath(); g.ellipse(X + x, y, w, h, .02, 0, TAU); g.fill(); } g.restore();
    hall(true); cap(true); g.strokeStyle = SUMI;
    // a bare plum tree and a pine
    const twig = (x, y, a, l, w, n) => { const q = [x + Math.cos(a) * l, y + Math.sin(a) * l]; g.fillStyle = '#2b3140'; stroke(g, curve([x, y], [x + Math.cos(a + .3) * l * .3, y + Math.sin(a + .3) * l * .3], [q[0] - Math.cos(a) * l * .3, q[1] - Math.sin(a) * l * .3], q, 5), w, r, t => 1 - t * .5); if (n) for (let i = 0; i < 2 + (r() > .5); i++) twig(...q, a + (r() - .5) * 1.7, l * (.6 + r() * .25), w * .62, n - 1); else { g.fillStyle = r() > .72 ? RED : SNOW; g.beginPath(); g.ellipse(q[0], q[1] - .001, .0042, .0026, 0, 0, TAU); g.fill(); } };
    twig(X + .385, .590, -1.45, .024, .0060, 4); g.fillStyle = '#2b3140'; stroke(g, curve([X + .285, .584], [X + .268, .566], [X + .30, .548], [X + .272, .512], 9), .009, r, t => 1 - t * .6); for (const [x, y, w] of [[.250, .556, .036], [.306, .546, .036], [.262, .531, .034], [.292, .519, .028], [.270, .505, .024]]) { g.fillStyle = '#2f4a50'; g.beginPath(); g.ellipse(X + x, y + .003, w, .0085, 0, 0, TAU); g.fill(); g.fillStyle = SNOW; g.beginPath(); g.ellipse(X + x - .001, y - .002, w * .9, .0062, 0, 0, TAU); g.fill(); }
  },
  // the snow of the near shore
  bank(g, L) {
    g.translate(0, -L.dy); const W = L.W, r = seeded(21), f = wave(6), by = L.by; g.beginPath(); g.moveTo(-.2, 1.2); for (let x = -.2; x <= W + .2; x += .01) g.lineTo(x, by(x)); g.lineTo(W + .2, 1.2); g.closePath(); g.save(); g.fillStyle = down(g, .76, 1.05, SNOW, '#eeeeea', '#d5dee4'); g.fill(); g.clip();
    // drifts: a crisp crest, a shade that melts downwards
    const drift = (x0, x1, y, h, a, tilt = 0) => { const P = [], n = 30, s = r() * 90; for (let i = 0; i <= n; i++) { const t = i / n; P.push([mix(x0, x1, t), y + tilt * (t - .5) - Math.sin(t * Math.PI) * h * .5 + (f(s + t * 5) - .5) * h * .55]); } const d = down(g, y - h * .6, y + h * 1.5, `rgba(122,147,176,${a})`, `rgba(150,172,196,${a * .5})`, 'rgba(190,205,218,0)'); g.fillStyle = d; g.beginPath(); g.moveTo(...P[0]); for (const q of P) g.lineTo(...q); for (let i = n; i >= 0; i--) { const t = i / n; g.lineTo(P[i][0], P[i][1] + Math.sin(t * Math.PI) * h * 2.2); } g.fill(); };
    const e = Math.max(W, 1.1); drift(-.15, L.tx - .10, .845, .030, .62, -.02); drift(L.tx - .42, L.tx + .34, .905, .026, .42, .03); drift(L.tx + .22, e + .1, .868, .026, .55, .035); drift(-.1, e * .5, .955, .034, .55, .03); drift(e * .42, e + .15, .965, .040, .62, -.035); drift(L.tx - .15, L.tx + .42, .838, .012, .5, .012); g.restore();
    g.fillStyle = 'rgba(52,72,100,.55)'; stroke(g, Array.from({ length: 160 }, (_, i) => { const x = -.15 + (W + .3) * i / 159; return [x, by(x) + .0008]; }), .0022, r, t => .4 + .8 * f(t * 30));
    // dry grass through the snow
    const tuft = (x, y, n, h) => { for (let i = 0; i < n; i++) { const a = (r() - .5) * 1.1, l = h * (.5 + r() * .6); g.fillStyle = r() > .3 ? '#4d4a46' : '#83715a'; stroke(g, curve([x + (r() - .5) * h * .35, y], [x + a * l * .2, y - l * .5], [x + a * l * .6, y - l * .9], [x + a * l * 1.15 + .008, y - l * (.8 + r() * .2)], 7), .0021, r, t => 1 - t * .85); } g.fillStyle = SNOW; g.beginPath(); g.ellipse(x, y + .002, h * .4, .0055, 0, 0, TAU); g.fill(); };
    for (const [x, n, h] of [[.10, 9, .05], [.16, 7, .036], [L.tx - .27, 8, .042], [L.tx + .285, 8, .044], [W - .10, 11, .058], [W - .17, 7, .038]]) if (x > 0 && x < W) tuft(x, by(x) + .012, n, h);
    const rock = (x, y, w) => { g.fillStyle = '#37455a'; g.beginPath(); smooth(g, [[x - w, y], [x - w * .8, y - w * .55], [x - w * .1, y - w * .8], [x + w * .7, y - w * .5], [x + w, y], [x, y + w * .14]]); g.fill(); g.fillStyle = SNOW; g.beginPath(); smooth(g, [[x - w * .98, y - w * .22], [x - w * .82, y - w * .72], [x - w * .1, y - w * 1.02], [x + w * .74, y - w * .7], [x + w * .8, y - w * .36], [x + w * .1, y - w * .52], [x - w * .5, y - w * .28]]); g.fill(); g.fillStyle = 'rgba(130,155,182,.5)'; g.beginPath(); smooth(g, [[x + w * .1, y - w * .62], [x + w * .7, y - w * .62], [x + w * .8, y - w * .36], [x + w * .1, y - w * .52]]); g.fill(); };
    rock(L.tx + .40, by(L.tx + .40) + .010, .034); rock(L.tx + .465, by(L.tx + .465) + .012, .019); if (W > 1.2) rock(.045, by(.045) + .008, .03);
  },
  // the gate: the way into the picture
  torii(g, L) {
    g.translate(0, -L.dy); const x = L.tx, u = L.ts, b = .806, Y = v => b - v * u, r = seeded(33), post = (s) => { const x0 = x + s * .178 * u, x1 = x + s * .150 * u, w = .0185 * u, P = (c, a, e, y0 = 0, y1 = .40) => { const m = v => mix(x0, x1, v / .40); shape(g, c, m(y0) + a * w, Y(y0), m(y1) + a * w * .86, Y(y1), m(y1) + e * w * .86, Y(y1), m(y0) + e * w, Y(y0)); }; P(RED, -1, 1); P('#d4513a', -1, -.45); P(RED_D, .35, 1); P('#262b38', -1.18, 1.18, -.004, .052); P('#3d4657', -1.18, -.6, -.004, .052); g.fillStyle = SNOW; g.beginPath(); smooth(g, [[x0 - w * 2.9, Y(-.012)], [x0 - w * 1.9, Y(.008)], [x0 - w * .9, Y(.020)], [x0 + w * .3, Y(.013)], [x0 + w * 1.7, Y(.014)], [x0 + w * 3, Y(-.012)], [x0, Y(-.022)]]); g.fill(); };
    // blue shadows laid on the snow, towards the viewer
    g.fillStyle = 'rgba(118,144,174,.34)'; for (const s of [-1, 1]) shape(g, g.fillStyle, x + s * .178 * u - .016 * u, Y(0), x + s * .178 * u + .016 * u, Y(0), x + s * .178 * u + .10 * u, Y(-.13), x + s * .178 * u + .055 * u, Y(-.13));
    const beam = (hw, y, h, rise, col, flare = 0) => { g.fillStyle = col; g.beginPath(); g.moveTo(x - hw, Y(y + rise)); g.quadraticCurveTo(x, Y(y - rise * .55), x + hw, Y(y + rise)); g.lineTo(x + hw + flare, Y(y + rise + h)); g.quadraticCurveTo(x, Y(y + h - rise * .55), x - hw - flare, Y(y + rise + h)); g.fill(); };
    post(-1); post(1);
    beam(.222 * u, .300, .030, 0, RED); beam(.222 * u, .300, .008, 0, RED_D); for (const s of [-1, 1]) shape(g, RED_D, x + s * .178 * u - .024 * u, Y(.298), x + s * .178 * u + .012 * u, Y(.298), x + s * .178 * u + .012 * u, Y(.332), x + s * .178 * u - .024 * u, Y(.332)); g.fillStyle = SNOW; g.beginPath(); g.moveTo(x - .224 * u, Y(.329)); for (let i = 0; i <= 24; i++) g.lineTo(x + (-.222 + .444 * i / 24) * u, Y(.338 + .007 * wave(12)(i * .6))); g.lineTo(x + .224 * u, Y(.329)); g.fill();
    shape(g, '#262b38', x - .026 * u, Y(.322), x + .026 * u, Y(.322), x + .026 * u, Y(.394), x - .026 * u, Y(.394)); shape(g, '#c99b4c', x - .0195 * u, Y(.330), x + .0195 * u, Y(.330), x + .0195 * u, Y(.386), x - .0195 * u, Y(.386)); shape(g, '#222a3a', x - .0165 * u, Y(.334), x + .0165 * u, Y(.334), x + .0165 * u, Y(.382), x - .0165 * u, Y(.382));
    g.fillStyle = '#e2c27a'; for (const q of [[[0, .378], [0, .345]], [[-.0095, .366], [-.0095, .345], [-.009, .3445], [.0095, .3445]], [[.0095, .366], [.0095, .343]]]) stroke(g, q.map(([a, v]) => [x + a * u, Y(v)]), .0034 * u, r, () => 1);   // mountain
    beam(.262 * u, .394, .026, .014, RED, .004 * u); beam(.262 * u, .394, .007, .014, RED_D, .001 * u); beam(.286 * u, .419, .017, .019, '#2b3343', .005 * u);
    // the snow it carries
    g.fillStyle = SNOW; g.beginPath(); const f = wave(4), top = [], bot = []; for (let i = 0; i <= 40; i++) { const t = i / 20 - 1, y = .436 + .019 * t * t - .0105 * (1 - t * t); top.push([x + t * .293 * u, Y(y + (.026 + .010 * (f(i * .45) - .5)) * Math.pow(1 - Math.pow(Math.abs(t), 7), .5))]); bot.push([x + t * .295 * u, Y(y - .005 - .006 * f(i * .8 + 30))]); } g.moveTo(...top[0]); for (const q of top) g.lineTo(...q); for (const q of bot.reverse()) g.lineTo(...q); g.fill(); g.fillStyle = 'rgba(130,155,182,.55)'; g.beginPath(); g.moveTo(...bot[0]); for (const q of bot) g.lineTo(...q); for (const q of [...bot].reverse()) g.lineTo(q[0], q[1] - .006 * u); g.fill();
    // straw rope and paper streamers
    const sag = t => [x + t * .162 * u, Y(.292 - .030 * (1 - t * t))]; g.fillStyle = '#b79a63'; stroke(g, Array.from({ length: 25 }, (_, i) => sag(i / 12 - 1)), .015 * u, r, t => .55 + Math.sin(t * Math.PI) * .55); g.fillStyle = 'rgba(80,62,38,.7)'; for (let i = 1; i < 34; i++) { const q = sag(i / 17 - 1); stroke(g, [[q[0] - .004 * u, q[1] + .006 * u], [q[0] + .004 * u, q[1] - .006 * u]], .0016 * u, r, () => 1); }
    for (const t of [-.62, -.21, .21, .62]) { let [a, c] = sag(t); c += .006 * u; g.fillStyle = '#fbfaf5'; const w = .0115 * u; for (let i = 0; i < (L.wide ? 4 : 2); i++) { const o = (i % 2 ? .45 : -.1) * w; shape(g, i % 2 ? '#dfe5e8' : '#fbfaf5', a + o - w * .5, c, a + o + w * .5, c + .002 * u, a + o + w * .5 + w * .2, c + .0155 * u, a + o - w * .3, c + .0135 * u); c += .0118 * u; } }
    // a stone lantern beside it
    if (L.W > 1.2) { const X = x - .34 * u, B = L.by(X) + .028, U = .165 * u, y = v => B - v * U, s = (c, ...p) => shape(g, c, ...p.map((v, i) => i % 2 ? y(v) : X + v * U)); s('rgba(112,138,168,.38)', -.12, 0, .16, 0, .62, -.42, .30, -.42); s('#77818d', -.20, 0, .20, 0, .15, .12, -.15, .12); s('#8a939d', -.075, .1, .075, .1, .065, .52, -.065, .52); s('#5f6a78', .02, .1, .075, .1, .065, .52, .02, .52); s('#77818d', -.10, .5, .10, .5, .17, .60, -.17, .60); s('#8a939d', -.125, .6, .125, .6, .125, .80, -.125, .80); s('#f4c274', -.06, .635, .06, .635, .06, .765, -.06, .765); s('#5f6a78', -.008, .635, .008, .635, .008, .765, -.008, .765); s('#525d6c', -.23, .795, .23, .795, .06, .95, -.06, .95); g.fillStyle = SNOW; g.beginPath(); smooth(g, [[X - .25 * U, y(.80)], [X - .22 * U, y(.88)], [X - .09 * U, y(1.01)], [X, y(1.10)], [X + .09 * U, y(1.01)], [X + .22 * U, y(.88)], [X + .25 * U, y(.80)], [X, y(.85)]]); g.fill(); g.beginPath(); g.ellipse(X, y(.605), .16 * U, .025 * U, 0, 0, TAU); g.fill(); g.beginPath(); g.ellipse(X, y(0), .30 * U, .05 * U, 0, 0, TAU); g.fill(); }
  },
  // a pine bough heavy with snow, very near
  bough(g, L) {
    const r = seeded(14), W = L.W, S = L.bs, at = (x, y) => [W + .06 - x * S, y * S - .02], pads = []; const limb = (a, b, c, d, w) => { const P = curve(at(...a), at(...b), at(...c), at(...d), 26); g.fillStyle = '#26262e'; stroke(g, P, w * S, r, t => 1 - t * .72); g.fillStyle = 'rgba(120,100,88,.35)'; stroke(g, P.map(([x, y]) => [x, y - w * S * .14]), w * S * .22, r, t => 1 - t * .8); g.fillStyle = SNOW; let i = 0; while (i < 25) { const n = 3 + Math.floor(r() * 7); stroke(g, P.slice(i, i + n).map(([x, y], j) => [x, y - w * S * (.42 * (1 - (i + j) / 36))]), w * S * .62, r, t => Math.sin(Math.min(1, t * 1.02) * Math.PI) * .9 + .1); i += n + Math.floor(r() * 3); } return P; };
    const main = limb([-.05, .03], [.18, .02], [.32, .16], [.66, .115], .034), b1 = limb([.17, .06], [.24, .16], [.27, .20], [.40, .235], .017), b2 = limb([.40, .115], [.46, .05], [.54, .045], [.60, .035], .013), b3 = limb([.04, .06], [.08, .16], [.10, .26], [.17, .335], .017), b4 = limb([.52, .125], [.58, .17], [.62, .175], [.70, .195], .010);
    // foliage: each mass is a row of buds with needles all round, then snow laid on it in uneven humps; needles stick out at the sides and through the snow
    const GREEN = ['#22383f', '#2c4a50', '#1d2c3a', '#35565a'], f = wave(17);
    const needles = (x, y, s, a0, a1, n) => { for (let i = 0; i < n; i++) { const a = mix(a0, a1, (i + r() * .9) / n), l = s * (.62 + r() * .5); g.fillStyle = GREEN[Math.floor(r() * 4)]; stroke(g, [[x, y], [x + Math.cos(a) * l * .5, y + Math.sin(a) * l * .42], [x + Math.cos(a) * l, y + Math.sin(a) * l * .74]], .0030 * S, r, t => 1 - t * .8); } };
    // [humps: place, height, spread], [buds: place], how far the needles hang, how ragged the lower edge is
    const KIND = [[[[-.35, .34, .40], [.30, .46, .52]], [-.45, .1, .5], 1, .5], [[[-.1, .40, .80]], [-.6, -.1, .55], .8, .9], [[[-.62, .30, .30], [-.08, .50, .36], [.55, .36, .38]], [-.72, -.25, .25, .72], 1.05, .7], [[[.22, .62, .50]], [-.35, .35], 1.25, .35], [[[-.72, .26, .24], [-.30, .40, .30], [.22, .34, .34], [.70, .44, .28]], [-.8, -.42, 0, .42, .8], .95, 1]];
    const mass = (x, y, w, kind, tilt) => { const [humps, buds, hang, rag] = KIND[kind], one = Math.min(w * .9, .062 * S), s = r() * 60; g.save(); g.translate(x, y); g.rotate(tilt);
      for (const b of buds) needles(b * w, one * .06, one * (.9 + r() * .3) * hang, -.18, Math.PI + .18, 30); needles(-w * .8, 0, one * .75, Math.PI * .80, Math.PI * 1.22, 12); needles(w * .8, 0, one * .75, -Math.PI * .22, Math.PI * .2, 12);
      const P = [], Q = [], n = 22; for (let i = 0; i <= n; i++) { const t = i / n * 2 - 1, e = Math.pow(1 - Math.pow(Math.abs(t), 3.2), .6); let h = 0; for (const [c, a, d] of humps) h = Math.max(h, a * Math.exp(-(((t - c) / d) ** 2) * 1.3)); P.push([t * w, -(h * .9 + .06) * one * e * (.88 + .24 * f(s + i * .8))]); Q.push([t * w * .97, one * (.02 + .30 * rag * Math.pow(f(s + 30 + i * .62), 2)) * e]); }
      g.fillStyle = SNOW; g.beginPath(); smooth(g, P.concat([...Q].reverse())); g.fill(); g.save(); g.clip(); g.fillStyle = 'rgba(128,154,184,.62)'; g.beginPath(); smooth(g, P.map(([a, b], i) => [a + one * .08, mix(b, Q[i][1], .58 + .22 * (f(s + 80 + i * .7) - .5))]).concat(Q.map(([a, b]) => [a, b + one]).reverse())); g.fill(); g.restore();
      for (let i = 0, m = 2 + Math.floor(w / one * 2); i < m; i++) { const u = (r() * 1.7 - .85) * w, a = -Math.PI * (.2 + r() * .6), v = -one * (.02 + r() * .16); needles(u, v, one * (.34 + r() * .2), a - .35, a + .35, 4); } g.restore(); };
    const put = (P, i, w, kind, tilt = 0, dy = .010) => pads.push([P[i][0], P[i][1] + dy * S, w * S, kind, tilt]);
    put(main, 7, .070, 1, -.10); put(main, 14, .098, 4, .05); put(main, 20, .050, 3, .02); put(main, 25, .074, 2, .10, .006); put(b1, 11, .034, 3, -.22); put(b1, 21, .078, 2, -.16); put(b1, 26, .034, 0, .16, .016); put(b2, 13, .030, 1, .10); put(b2, 25, .054, 0, .06, .008); put(b3, 9, .036, 0, -.30); put(b3, 19, .066, 1, -.24); put(b3, 26, .046, 3, -.10, .008); put(b4, 24, .058, 0, -.10, .008);
    pads.sort((a, b) => a[1] - b[1]); for (const p of pads) mass(...p);
  },
};
/** the wanderer, seen from his left side, going left; feet at 0,0, one unit tall. ph = phase of the step, go = length of the step 0..1, rest = he waits, wd = phase of the wind */
function wanderer(g, ph, go, rest, wd) {
  const r = seeded(3), bob = rest ? .010 + .003 * Math.sin(wd) : -.012 * Math.cos(ph * 2) * go, lean = rest ? -.045 : -.115 - .03 * go, INK = '#141823', fl = Math.sin(wd) * .020, f2 = Math.sin(wd + 1.4) * .028, X2 = P => P.flatMap(([x, y, hard]) => hard ? [[x, y], [x, y]] : [[x, y]]);
  // a flat colour, then an ink line that swells and thins like the strokes of the title; a point with a third value is a sharp corner
  const line = (P, w, seed) => { const n = P.length, q = []; for (let i = 0; i <= n; i++) { const a = P[(i + n - 1) % n], b = P[i % n], c = P[(i + 1) % n]; for (const t of [0, .33, .66]) { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], e = [(b[0] + c[0]) / 2, (b[1] + c[1]) / 2], u = 1 - t; q.push([u * u * m[0] + 2 * u * t * b[0] + t * t * e[0], u * u * m[1] + 2 * u * t * b[1] + t * t * e[1]]); } } g.fillStyle = INK; stroke(g, q, w, r, t => .28 + .95 * Math.abs(Math.sin(t * 7.5 + seed))); };
  const form = (c, P, w = .012, seed = 0) => { const q = X2(P); g.fillStyle = c; g.beginPath(); smooth(g, q); g.fill(); if (w) line(q, w, seed); };
  const fold = (c, w, ...p) => { g.fillStyle = c; stroke(g, curve(...p, 9), w, r, t => 1.15 - t); };
  const turn = () => { g.save(); g.translate(0, bob - .50); g.rotate(lean); g.translate(0, .50); };

  // one leg: wide hakama down to the middle of the calf, wrapped shin, boot of plaited straw
  const leg = (p, near) => {
    const a = rest ? (near ? .36 : -.13) : .45 * Math.sin(p) * go + .03, kn = rest ? (near ? .20 : .02) : .10 + .74 * go * Math.max(0, Math.cos(p)) ** 1.4, hx = near ? -.004 : .016, hy = -.50 + bob, kx = hx - Math.sin(a) * .25, ky = hy + Math.cos(a) * .25, sh = a - kn, fx = kx - Math.sin(sh) * .235, lift = rest ? 0 : Math.max(0, -.006 - (ky + Math.cos(sh) * .235)), fy = -.006 - lift, tip = lift * 2.2, at = (t, o) => [mix(kx, fx, t) + Math.cos(sh) * o, mix(ky, fy, t) + Math.sin(sh) * o];
    form(near ? '#d3c4a2' : '#a2987f', [at(.35, -.046), at(.72, -.036), at(.97, -.034), at(.97, .036), at(.72, .044), at(.35, .050)], near ? .009 : 0, 1); if (near) for (const t of [.66, .76, .86]) { g.fillStyle = 'rgba(92,72,46,.75)'; stroke(g, [at(t, -.038), at(t + .035, 0), at(t, .040)], .009, r, () => 1); }
    g.save(); g.translate(fx, fy); g.rotate(tip); g.scale(.86, .82); form(near ? '#b08d55' : '#7d6a4a', [[-.108, .008, 1], [-.104, -.020], [-.060, -.040], [-.030, -.066], [.042, -.066], [.052, -.030], [.050, .010, 1]], near ? .011 : .007, 2); g.fillStyle = '#33291d'; stroke(g, [[-.112, .008], [-.03, .013], [.054, .009]], .014, r, () => 1); if (near) { g.fillStyle = 'rgba(82,60,32,.7)'; stroke(g, [[-.074, -.034], [-.060, -.012], [-.062, .004]], .007, r, () => 1); stroke(g, [[-.032, -.060], [-.018, -.030], [-.022, .004]], .007, r, () => 1); } g.restore();
    const hem = rest ? .50 : .52, bk = near ? .118 : .100, [ax, ay] = at(hem, -.094), [bx, by] = at(hem - .01, bk), [cx, cy] = at(hem + .035, .008);
    form(near ? '#2b3f66' : '#1b2843', [[hx - .092, hy - .05], [mix(hx, kx, .55) - .100, mix(hy, ky, .55)], [kx - .100, ky + .01], [ax, ay, 1], [cx, cy], [bx, by, 1], [kx + .108, ky - .01], [mix(hx, kx, .5) + .108, mix(hy, ky, .5)], [hx + .092, hy - .05]], near ? .012 : .008, near ? .6 : 2);
    if (near) { for (const o of [-.052, -.006, .050]) fold('rgba(14,20,36,.80)', .011, [hx + o * .8, hy + .10], [mix(hx, kx, .8) + o, mix(hy, ky, .8)], [kx + o, ky + .04], at(hem - .02, o * 1.12)); fold('rgba(108,134,176,.65)', .010, [hx - .072, hy + .10], [mix(hx, kx, .8) - .078, mix(hy, ky, .8)], [kx - .078, ky + .03], at(hem - .03, -.072)); } };
  g.fillStyle = 'rgba(92,118,150,.42)'; g.beginPath(); g.ellipse(.07, .008, .22, .026, 0, 0, TAU); g.fill();
  leg(ph + Math.PI, false);
  // the back panel of the coat, thrown behind by the wind
  turn(); form('#7d1d15', [[.00, -.56], [.10, -.57], [.19, -.44], [.285 + f2, -.325 + fl * .5, 1], [.235 + f2, -.262 + fl], [.15, -.268], [.04, -.33]], .010, 1); g.restore(); leg(ph, true); turn();
  // the coat: one long falling shape, its hem in three slow waves
  const swing = rest ? .01 : .035 * go * Math.sin(ph); form(RED, [[-.050, -.862], [-.100, -.800], [-.112, -.700], [-.090, -.590], [-.112 - swing * .4, -.450], [-.150 - swing, -.292, 1], [-.085 - swing, -.262], [-.020, -.284], [.045, -.252], [.110 + fl, -.272], [.182 + fl, -.246, 1], [.168, -.410], [.108, -.575], [.140, -.690], [.106, -.800], [.050, -.858]], .014, .3);
  form('rgba(110,20,14,.62)', [[.040, -.560], [.104, -.565], [.162, -.410], [.174 + fl, -.256, 1], [.110 + fl, -.280], [.070, -.420]], 0); for (const [a, b, w] of [[-.052, -.092 - swing, .014], [.004, .004, .017], [.052, .096 + fl, .015]]) fold('rgba(84,14,12,.85)', w, [b, -.275], [mix(a, b, .75), -.36], [a, -.45], [a * .9, -.545]); fold('#e0644a', .016, [-.090, -.575], [-.108, -.47], [-.124, -.40], [-.136 - swing, -.305]);
  form('#1c2740', [[-.096, -.626, 1], [.112, -.640, 1], [.104, -.560, 1], [-.092, -.546, 1]], .008, 1); g.fillStyle = '#c99b4c'; stroke(g, [[-.092, -.588], [0, -.594], [.106, -.602]], .011, r, () => 1);
  // the sword, edge up in the sash
  g.fillStyle = '#12151f'; stroke(g, curve([-.070, -.594], [.08, -.560], [.24, -.500], [.400, -.392], 12), .038, r, t => 1.02 - t * .2); g.fillStyle = 'rgba(150,170,196,.7)'; stroke(g, curve([-.03, -.594], [.10, -.566], [.24, -.510], [.37, -.424], 10), .007, r); g.fillStyle = '#c99b4c'; stroke(g, [[.372, -.412], [.385, -.402], [.400, -.392]], .036, r, () => 1); g.fillStyle = '#b9a98a'; stroke(g, [[.052, -.592], [.066, -.548], [.056, -.500]], .014, r, () => 1);
  g.fillStyle = '#3a302a'; stroke(g, curve([-.075, -.596], [-.13, -.614], [-.19, -.640], [-.255, -.676], 8), .036, r, () => 1); g.fillStyle = '#b9a77e'; for (const t of [.25, .5, .75]) { const x = mix(-.085, -.250, t), y = mix(-.600, -.673, t); stroke(g, [[x - .008, y - .014], [x, y], [x + .008, y + .014]], .008, r, () => 1); } g.fillStyle = '#c99b4c'; stroke(g, [[-.076, -.632], [-.086, -.598], [-.082, -.562]], .020, r, () => 1);
  // the hand rests on the hilt; the wide sleeve hides the arm and hangs below it
  const el = rest ? 0 : .012 * go * Math.sin(ph + .6); form('#c99a78', [[-.084, -.636], [-.128, -.650], [-.158, -.626], [-.150, -.592], [-.112, -.580], [-.078, -.596]], .009, 1); g.fillStyle = INK; for (const o of [0, .017]) stroke(g, [[-.150 + o, -.632], [-.146 + o, -.612], [-.142 + o, -.596]], .005, r, () => 1);
  form('#1c2740', [[-.090, -.668], [-.066, -.690], [-.020, -.600], [-.030, -.520], [-.070, -.540]], 0); form('#cb3a26', [[-.020, -.838], [.050, -.850], [.104, -.800], [.136 + el, -.700], [.150 + el, -.610], [.156 + el, -.452 + fl * .4, 1], [.070, -.462 + fl * .4], [-.022, -.505, 1], [-.048, -.560], [-.074, -.672, 1], [.004, -.700], [-.018, -.765]], .014, 1.4);
  form('rgba(110,20,14,.55)', [[.078, -.770], [.124 + el, -.700], [.140 + el, -.600], [.146 + el, -.464 + fl * .4, 1], [.084, -.478], [.104, -.600]], 0); fold('rgba(84,14,12,.8)', .013, [.060, -.690], [.082, -.62], [.066, -.55], [.040, -.500]); fold('rgba(84,14,12,.65)', .010, [.020, -.690], [.010, -.63], [.010, -.57], [-.004, -.520]);
  // scarf: two tails in the wind, then the turn round the neck
  const hd = rest ? .014 : 0, tail = (off, len, w, c, a) => { const P = []; for (let i = 0; i <= 14; i++) { const s = i / 14; P.push([.02 + s * len, -.852 + off * s + Math.sin(wd + a - s * 5.2) * .085 * s + .05 * s * s]); } g.fillStyle = INK; stroke(g, P, w + .016, seeded(2), t => .62 + t * .5); g.fillStyle = c; stroke(g, P, w, seeded(2), t => .60 + t * .5); g.fillStyle = 'rgba(150,130,100,.45)'; stroke(g, P.map(([x, y]) => [x, y + w * .22]), w * .35, seeded(4), t => .8); };
  tail(.10, .43, .058, '#cdbd9b', 1.1); tail(-.02, .60, .070, CREAM, 0); g.translate(-hd, hd);
  form('#c99a78', [[-.108, -.930], [-.118, -.890], [-.104, -.852], [-.050, -.845], [-.010, -.880], [-.020, -.935]], .008, 0); form('#17181f', [[-.045, -.950], [.020, -.945], [.030, -.880], [-.004, -.858], [-.030, -.880], [-.030, -.915]], 0); form(CREAM, [[-.112, -.862], [-.065, -.880], [.026, -.886], [.062, -.846], [.026, -.800], [-.056, -.802], [-.112, -.828]], .011, .8); fold('rgba(130,108,76,.8)', .012, [-.112, -.838], [-.05, -.818], [0, -.826], [.052, -.856]);
  // straw hat, low over the eyes, with its snow
  g.save(); g.translate(-.050, -.928); g.rotate(rest ? -.25 : -.13); g.scale(.86, .92); form('#5e4a2c', [[-.196, .006], [-.10, .034], [.10, .034], [.196, .006], [0, -.02]], 0); form('#c4a468', [[-.204, .014, 1], [-.110, -.036], [-.030, -.104], [.012, -.114], [.040, -.098], [.110, -.036], [.204, .014, 1], [0, .046]], .012, .4); g.strokeStyle = 'rgba(96,72,40,.65)'; g.lineWidth = .006; for (const e of [-.14, -.08, -.02, .05, .11, .16]) { g.beginPath(); g.moveTo(e * .08, -.09); g.quadraticCurveTo(e * .6, -.04, e, .020); g.stroke(); }
  form('#fbfaf5', [[-.125, -.028], [-.070, -.076], [-.010, -.132], [.050, -.108], [.140, -.024], [.085, -.036], [.040, -.056], [-.020, -.040], [-.070, -.050]], .006, 2); g.restore(); g.restore();
}

// ------------------------------------------------------------------ the picture
function Painter(canvas, post) {
  const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' }); if (!gl) throw new Error('webgl');
  const cv = (w, h) => { if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(w, h); const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); gl.attachShader(p, x); p.sh = (p.sh || []).concat(x); } gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); return { p, u: {}, ok: false }; };
  const P = { layer: prog(QUAD, LAYER), paper: prog(QUAD, PAPER), art: prog(QUAD, ART), mist: prog(QUAD, MIST), flake: prog(FLAKE_V, FLAKE_F), step: prog(STEP_V, STEP_F) };
  const use = o => { if (!o.ok) { if (!gl.getProgramParameter(o.p, gl.LINK_STATUS)) throw new Error('shader ' + o.p.sh.map(s => gl.getShaderInfoLog(s)).join(' ')); const n = gl.getProgramParameter(o.p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(o.p, i); o.u[a.name] = [gl.getUniformLocation(o.p, a.name), a.type]; } o.ok = true; } gl.useProgram(o.p); set(o, { W: L.W, T: time, N: 0 }); return o; };
  const set = (o, v) => { for (const k in v) { const u = o.u[k]; if (!u) continue; const x = v[k]; if (u[1] === gl.FLOAT) gl.uniform1f(u[0], x); else if (u[1] === gl.FLOAT_VEC2) gl.uniform2fv(u[0], x); else if (u[1] === gl.FLOAT_VEC3) gl.uniform3fv(u[0], x); else if (u[1] === gl.FLOAT_VEC4) gl.uniform4fv(u[0], x); else gl.uniform1i(u[0], x); } };
  const tex = (src, o = {}) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, o.raw ? 0 : 1); if (src.data) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, src.width, src.height, 0, gl.RGBA, gl.UNSIGNED_BYTE, src.data); else if (src.empty) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, src.width, src.height, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, o.tile ? gl.REPEAT : gl.CLAMP_TO_EDGE); return t; };
  const bind = (t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); };
  const buf = data => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); return b; }, attr = (b, n) => { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, n, gl.FLOAT, false, 0, 0); };
  const quad = buf(new Float32Array([0, 0, 1, 0, 0, 1, 1, 1])), rnd = seeded(77), flakes = buf(new Float32Array(1600).map(rnd)); let prints = null, nPrints = 0;
  const noise = tex({ width: 256, height: 256, data: new Uint8Array(262144).map(() => rnd() * 256) }, { tile: true, raw: true });
  let sealT = null, sealRect = [0, 0, 0, 0], L = { W: 16 / 9 }, S = 720, time = 0, titleT = null, orderT = null, fibre = null, sprites = null, layers = {}, queue = [], calm = false, titleRect = [0, 0, 0, 0], started = 0;
  let fixed = false, slow = 0, phase = 0, pace = 0, wash = 0, lit = false, free = false, k = 0, since = 0, shown = 0, vel = 0, walked = 0, still = 1, isReady = false, stamped = 0, open = 0, asked = false, opened = false, failed = false, dead = false, closing = 0, drawn = 0, worst = 0;

  // ---- place of things for this window
  function lay(W) {
    // upright: the sentence keeps the snow below his path, so the near shore stands higher (dy), and the gate is tall enough to hold the whole pavilion between its posts
    const wide = W > 1.15, tx = wide ? W * .5 - .085 : W * .5, ts = wide ? 1 : Math.min(.76, W * 1.62), dy = wide ? 0 : .075, f = wave(2), px = wide ? W * .5 + .338 : tx + .004, py = wide ? .604 : .634;
    const by = x => .812 - .026 * Math.exp(-(((x - tx) / .34) ** 2)) + .034 * ss(tx + .2, tx + .95, x) - .012 * ss(tx - .3, tx - .8, x) + (f(x * 5) - .5) * .008;
    const end = [tx + .035 * ts, wide ? .846 : .838], run = Math.min(W - tx + .02, 1.9), A = wide ? [[tx + run, .925], [tx + run * .72, .985], [tx + run * .42, .865], end] : [[W + .06, .888], [W * .62, .915], [W * .30, .895], end], path = curve(...A, 90).map(([x, y]) => [x, y - dy]), cum = [0]; for (let i = 1; i < path.length; i++) cum.push(cum[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], (path[i][1] - path[i - 1][1]) * 1.5));
    const len = cum[cum.length - 1], at = t => { const d = cl(t) * len; let i = 0; while (i < cum.length - 2 && cum[i + 1] < d) i++; const q = (d - cum[i]) / (cum[i + 1] - cum[i]), a = path[i], b = path[i + 1]; return [mix(a[0], b[0], q), mix(a[1], b[1], q), Math.atan2(b[1] - a[1], b[0] - a[0])]; };
    return { W, tx, ts, px, py, dy, by, at, len, wide, bs: wide ? 1 : .46, ps: wide ? 1 : ts * .66, tall: wide ? .172 : .125, C: [tx, .60 - dy * .4] };
  }
  // ---- layers: rect in picture units, hours of the brush, what paints it
  const order = f => { const c = cv(128, 96), g = c.getContext('2d', { willReadFrequently: true }); f(g, 128, 96); const t = tex(c, { raw: true }); return t; };
  const sweep = (...a) => (g, w, h) => { const [x0, y0, x1, y1] = a, d = g.createLinearGradient(x0 * w, y0 * h, x1 * w, y1 * h); d.addColorStop(0, '#000'); d.addColorStop(1, '#fff'); g.fillStyle = d; g.fillRect(0, 0, w, h); };
  const DEF = () => { const W = L.W, u = L.ts, m = .10; return {
    sky: { art: 0, R: [0, 0, W, .60], when: [.05, .36], soft: .30, wet: .35, o: sweep(1, .15, 0, .75) }, cone: { art: 1, R: [-m, .10, W + 2 * m, .48], when: [.07, .27], soft: .14, wet: .2, o: sweep(.5, 0, .56, 1) }, rocks: { art: 2, R: [-m, .04, W + 2 * m, .54], when: [.20, .46], soft: .12, wet: .4, o: sweep(1, .4, 0, .5) },
    shore: { draw: 'shore', R: [-m, .36, W + 2 * m, .235], when: [.36, .54], soft: .10, wet: .2, o: sweep(0, .5, 1, .5) }, water: { art: 3, R: [-m, .55, W + 2 * m, .36], when: [.43, .62], soft: .22, wet: .4, o: sweep(.9, 0, .5, 1), wob: .010 },
    pavilion: { draw: 'pavilion', R: [L.px - .44, .32 + L.py - .604, .98, .54], when: [.54, .72], soft: .10, wet: .1, o: (g, w, h) => { sweep(0, 1, 0, 0)(g, w, h); } }, bank: { draw: 'bank', R: [-m, .72 - L.dy, W + 2 * m, .36 + L.dy], when: [0, .13], soft: .16, wet: .1, o: sweep(1, .3, 0, .6) },
    torii: { draw: 'torii', R: [L.tx - .52 * u, .806 - L.dy - .50 * u, .86 * u, .66 * u], when: [.62, .86], soft: .07, wet: .15, o: (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); const X = v => (v + .52) / .86 * w, Y = v => (.50 - v) / .66 * h, bar = (x0, x1, y0, y1, a, b, vert) => { const d = vert ? g.createLinearGradient(0, Y(y0), 0, Y(y1)) : g.createLinearGradient(X(x0), 0, X(x1), 0); for (const [i, v] of [[0, a], [1, b]]) d.addColorStop(i, `rgb(${v},${v},${v})`); g.fillStyle = d; g.fillRect(X(x0), Y(y1), X(x1) - X(x0), Y(y0) - Y(y1)); }; bar(-.52, .34, -.16, .24, 0, 225, false); bar(-.52, -.25, -.16, .24, 190, 250, true); bar(-.25, -.10, -.16, .30, 0, 80, true); bar(.10, .34, -.16, .30, 60, 130, true); bar(-.10, .10, .2, .296, 190, 245, false); bar(-.32, .32, .296, .345, 125, 165, false); bar(-.05, .05, .345, .393, 195, 205, false); bar(-.32, .32, .388, .50, 160, 225, false); } },
    bough: { draw: 'bough', R: [W + .10 - .92 * L.bs, -.06, .92 * L.bs, .50 * L.bs + .02], when: [.28, .52], soft: .12, wet: .1, o: sweep(1, 0, .1, .7) } }; };
  function build(l) {
    const [x, y, w, h] = l.R; l.order = order(l.o); if (l.art != null) { const pw = Math.ceil(w * S), ph = Math.ceil(h * S); l.tex = tex({ empty: true, width: pw, height: ph }); const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, l.tex, 0); gl.viewport(0, 0, pw, ph); gl.disable(gl.BLEND); const o = use(P.art); bind(noise, 0); attr(quad, 2); const W = L.W; set(o, { W: W, mode: l.art, VX: W > 1.15 ? W * .5 - .115 : W * .74, keep: [titleRect[0], titleRect[0] + titleRect[2]] }); gl.uniform1f(o.u.W[0], W); set(o, { R: l.R, V: [0, 0, 1, 0], C: [0, 0] }); drawTo(o, l.R); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb); }
    else { const c = cv(Math.ceil(w * S), Math.ceil(h * S)), g = c.getContext('2d', { willReadFrequently: true }); g.scale(S, S); g.translate(-x, -y); DRAW[l.draw](g, L); l.tex = tex(c); } l.done = true;
  }
  // the art shader shares its vertex shader with the layers, which places things on the screen: a texture is filled through a second, plain one
  const plain = prog(`#version 300 es
in vec2 a; uniform vec4 R; out vec2 p; void main(){ p = R.xy + a * R.zw; gl_Position = vec4(a * 2. - 1., 0., 1.); }`, ART); P.art = plain;
  const drawTo = () => gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  function paintSprites() { const h = Math.ceil(L.tall * S * 1.16), w = Math.ceil(L.tall * S * 1.06), c = cv(w * 8, h * 6), g = c.getContext('2d', { willReadFrequently: true }); for (let i = 0; i < 48; i++) { g.save(); g.beginPath(); g.rect((i % 8) * w, (i >> 3) * h, w, h); g.clip(); g.translate((i % 8) * w + w * .33, (i >> 3) * h + h * .955); g.scale(L.tall * S, L.tall * S); const f = (i % 16) / 16 * TAU; wanderer(g, f, i < 16 ? 1 : i < 32 ? 0 : .42, i > 15 && i < 32, f); g.restore(); } if (sprites) gl.deleteTexture(sprites); sprites = tex(c); }
  function paintPrints() { const a = [], n = Math.round(L.len / .030); for (let i = 0; i < n; i++) { const t = (i + .2) / n, [x, y, d] = L.at(t), s = i % 2 ? 1 : -1, q = .0042; a.push(x + Math.sin(d) * q * s, y - Math.cos(d) * q * s * .8 + (s > 0 ? .0018 : -.0018), t, d); } prints = buf(new Float32Array(a)); nPrints = n; }
  function paintFibre() { const n = 512, c = cv(n, n), g = c.getContext('2d', { willReadFrequently: true }), r = seeded(41); g.fillStyle = '#f7f7f7'; g.fillRect(0, 0, n, n); const all = f => { for (const x of [-n, 0, n]) for (const y of [-n, 0, n]) { g.save(); g.translate(x, y); f(); g.restore(); } };
    for (let i = 0; i < 26; i++) { const x = r() * n, y = r() * n, q = 40 + r() * 110, up = r() > .5; all(() => { const d = g.createRadialGradient(x, y, 0, x, y, q); d.addColorStop(0, up ? 'rgba(255,255,255,.35)' : 'rgba(214,214,214,.30)'); d.addColorStop(1, 'rgba(235,235,235,0)'); g.fillStyle = d; g.fillRect(x - q, y - q, q * 2, q * 2); }); }
    for (let i = 0; i < 420; i++) { let x = r() * n, y = r() * n, a = r() * TAU; const pts = [[x, y]]; for (let j = 0, m = 6 + r() * 20; j < m; j++) { a += (r() - .5) * .55; x += Math.cos(a) * 2.4; y += Math.sin(a) * 2.4; pts.push([x, y]); } g.lineWidth = .35 + r() * .6; g.strokeStyle = r() > .5 ? 'rgba(255,255,255,.8)' : 'rgba(176,170,160,.24)'; all(() => { g.beginPath(); for (const q of pts) g.lineTo(...q); g.stroke(); }); } fibre = tex(c, { tile: true }); }

  this.resize = (w, h, dpr, rect) => {
    const cap = Math.min(dpr, 2, Math.sqrt(2.5e6 / (w * h))); canvas.width = Math.max(2, Math.round(w * cap)); canvas.height = Math.max(2, Math.round(h * cap)); S = canvas.height; [titleRect, sealRect] = [rect.slice(0, 4), rect.slice(4)]; const W = w / h; if (Math.abs(W - L.W) < 1e-3 && L.at && Math.abs(S - L.S) < 2) return; L = lay(W); L.S = S;
    for (const n in layers) { gl.deleteTexture(layers[n].tex); gl.deleteTexture(layers[n].order); } layers = DEF(); paintPrints(); if (!fibre) paintFibre(); queue = ['bank', 'sprites', 'sky', 'cone', 'rocks', 'bough', 'shore', 'water', 'pavilion', 'torii'];
  };
  this.title = (t, o) => { titleT = tex(t); orderT = tex(o, { raw: true }); };
  this.seal = paths => { const c = cv(256, 256), g = c.getContext('2d', { willReadFrequently: true }); g.scale(4, 4); paths.forEach(([d, w], i) => { const q = new Path2D(d); if (!w) { g.fillStyle = RED; g.fill(q); } else { g.strokeStyle = '#f3eee2'; g.lineWidth = w; g.lineCap = 'round'; g.stroke(q); } }); sealT = tex(c); };
  this.progress = (v, z = 0) => { slow = Math.max(slow, z); if (v > k) { if (v - k > .004) since = 0; else since *= .9; k = v; } };
  this.go = () => { opened = true; };   // the page answers: its own title is up and it draws again, the picture may open
  this.ready = () => { isReady = true; k = 1; }; this.fail = () => { failed = true; }; this.calm = v => { calm = v; }; this.close = () => { closing = closing || 1e-4; }; this.dead = () => dead; this.kill = () => { dead = true; gl.getExtension('WEBGL_lose_context')?.loseContext(); };
  this.hold = v => { shown = walked = v; k = 0; fixed = true; started = 9; };   // for pictures of a given moment

  const pan = d => calm ? [0, 0] : [Math.sin(time * .16) * .011 * d, Math.cos(time * .12) * .0035 * d];
  this.frame = dt => {
    if (dead || !L.at) return; worst = Math.max(worst * .98, dt); time += dt; since += dt; if (queue.length) { const n = queue.shift(); n === 'sprites' ? paintSprites() : build(layers[n]); if (isReady && queue.length) { const q = queue.shift(); q === 'sprites' ? paintSprites() : build(layers[q]); } }
    if (titleT) started += dt; const e = calm ? 1 : .9;
    // the share that is shown: never backwards, never still; it creeps towards the next known step and only the finished game brings it to 1
    if (!failed && !fixed && !queue.length | shown < .3) { const a = share(k, slow), aim = isReady ? 1 : a + (after(k, slow) - a) * .92 * since / (since + 2.6 + 9 * slow), top = isReady ? 2.6 : .34, want = cl((aim - shown) * (isReady ? 13 : 2.6), 0, top) + (isReady && shown < 1 ? .4 : 0); vel += (want - vel) * Math.min(1, dt * (isReady ? 22 : 5)); shown = Math.min(isReady ? 1 : .985, shown + vel * dt); }
    const step0 = walked; walked = Math.max(walked, shown); const v = (walked - step0) / dt * L.len / (L.tall * .80), there = walked > .984 || failed && wash >= 1 || fixed && walked >= 1; pace += (v - pace) * Math.min(1, dt * 5);
    // he never stands before the gate: when the load is slow he trudges, with short steps, one every second and a half at least
    phase += dt * (there ? v : Math.max(v, .33)); still += ((there ? 1 : 0) - still) * Math.min(1, dt * 6); if (failed) wash = Math.min(1, wash + dt / (calm ? .4 : 1.3));
    if (isReady && shown >= 1 && !queue.length && !failed) { if (!stamped) { stamped = 1e-6; post({ stamp: 1 }); } stamped += dt; if (stamped > .26 || calm) { if (!asked) { asked = true; post({ open: 1 }); } if (opened || stamped > 3) open = Math.min(1, open + dt / (calm ? .5 : 1.65)); if (!lit && open > (calm ? .45 : .15)) { lit = true; post({ lit: 1 }); } if (!free && open > (calm ? .8 : .86)) { free = true; post({ free: 1 }); }; } } if (closing) { closing += dt / .28; if (closing >= 1) { dead = true; post({ done: 1 }); return; } } if (open >= 1) { dead = true; post({ done: 1 }); return; }
    draw(); if (++drawn === 1) post({ first: 1 });
  };
  function draw() {
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); const normal = () => gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); normal(); bind(noise, 0); attr(quad, 2);
    const W = L.W, full = [0, 0, W, 1], C = L.C, g = ss(0, .62, open) * (.8 + .2 * open), rush = calm ? 0 : Math.pow(open, 2.4), out = 1 - ss(.74, .90, open), cor = ss(0, .34, open), gone = calm ? 1 - g : 1;
    const paper = (kind, k = 1) => { const o = use(P.paper); if (fibre) bind(fibre, 1); set(o, { A: 1, R: full, V: [0, 0, 1, 0], C, kind, k, B: [titleRect[0], titleRect[1], titleRect[2], titleRect[3] + (L.wide ? .24 : .04)] }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    const V = d => { const [x, y] = pan(d); return [x, y + rush * d * .10, 1 + rush * Math.pow(d, 1.5) * 15, 0]; };
    const layer = (n, d, fade = 1) => { const l = layers[n]; if (!l?.done) return; const a = cl((shown - l.when[0]) / (l.when[1] - l.when[0])); if (a <= 0) return; const o = use(P.layer); bind(l.tex, 1); bind(l.order, 2); set(o, { A: 1, O: 2, R: l.R, V: V(d), C, k: a, soft: l.soft, wet: l.wet, fade, wob: calm ? 0 : l.wob ?? 0, cs: [l.R[2], l.R[3]], cell: [0, 0, 1, 1], kind: calm ? 2 : 0 }); if (calm) set(o, { fade: fade * a }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    const mist = (y, h, tone, k, side = 0) => { if (k <= 0) return; const o = use(P.mist); set(o, { R: [-.05, y - h * 1.6, W + .1, h * 3.2], V: [...pan(.12), 1, 0], C, band: [y, h], tone, k, side }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    const snow = (from, n, D, blur, K, wind) => { const o = use(P.flake); attr(flakes, 4); set(o, { px: S, D, blur, K, wind }); if (calm) gl.uniform1f(o.u.T[0], 3); gl.drawArrays(gl.POINTS, from, Math.min(400 - from, Math.round(n * Math.min(1.6, .5 + W * .3)))); attr(quad, 2); }, fall = ss(.02, .16, shown) * gone;
    paper(0); layer('sky', 0); layer('cone', .05); mist(.50, .05, [.93, .885, .82], .8 * ss(.14, .3, shown)); layer('rocks', .09); mist(.535, .038, [.94, .915, .868], .92 * ss(.28, .46, shown)); snow(0, 90, [.0052, .020, .004, .8], .0, fall, .6);
    layer('shore', .13); layer('water', .16); layer('pavilion', .17); if (titleRect[2]) mist(titleRect[1] + titleRect[3] + .035, .085, [.925, .895, .84], .93 * ss(.34, .5, shown), Math.min(W, titleRect[0] + titleRect[2] + .10)); snow(90, 110, [.0085, .042, .007, .92], .05, fall, .8);
    if (open > 0) { if (calm) { gl.blendFuncSeparate(gl.ZERO, gl.CONSTANT_ALPHA, gl.ZERO, gl.CONSTANT_ALPHA); gl.blendColor(0, 0, 0, gone); paper(0); } else { paper(3, g); gl.blendFunc(gl.ZERO, gl.SRC_ALPHA); paper(2, g); paper(4, cor); } normal(); }
    const nf = out * gone; layer('bank', .55, nf); layer('torii', .62, nf);
    if (nf > 0 && layers.bank?.done) { const o = use(P.step); attr(prints, 4); set(o, { px: S, dy: L.dy, k: walked * .994, V: V(.55), C, fade: nf * .95 }); gl.drawArrays(gl.POINTS, 0, nPrints); attr(quad, 2); }
    if (sprites && nf > 0) { const [x, y] = L.at(walked), z = (.62 + (y + L.dy - .78) * 2.4) / .80, h = L.tall * 1.16 * z, w = L.tall * 1.06 * z, d = fixed ? walked * L.len / (L.tall * .80) : phase, wnd = calm ? 0 : time * .62; const sp = (i, a) => { const o = use(P.layer); bind(sprites, 1); set(o, { A: 1, O: 2, R: [x - w * .33, y - h * .955, w, h], V: V(.55), C, k: 1, soft: .1, wet: 0, fade: a, wob: 0, cell: [(i % 8) / 8, (i >> 3) / 6, 1 / 8, 1 / 6], kind: 2 }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }; const a = nf * ss(.012, .045, shown); const F = v => Math.floor((v % 1) * 16) % 16; if (still > .5) sp(16 + F(wnd), a); else sp((pace < .24 && !fixed ? 32 : 0) + F(d), a); }
    layer('bough', 1.0, nf); if (open > 0 && !calm) { normal(); if (open < .5) paper(5, cor); gl.blendFunc(gl.ZERO, gl.SRC_ALPHA); paper(4, cor); normal(); }
    if (wash > 0) { gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA); gl.blendColor(0, 0, 0, ss(0, 1, wash)); paper(0); normal(); }
    if (titleT && started > 0 && !opened) { const o = use(P.layer); bind(titleT, 1); bind(orderT, 2); set(o, { A: 1, O: 2, R: titleRect, V: [0, 0, 1, 0], C, k: calm ? 1 : cl(started / 1.7), soft: .05, wet: 0, fade: 1, wob: 0, cell: [0, 0, 1, 1], kind: 1, tint: [.106, .137, .192, 1] }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
    if (sealT && stamped && !opened) { const q = cl(stamped / .13), z = mix(1.75, 1, q * q) - .05 * Math.sin(cl((stamped - .13) / .1) * Math.PI), [x, y, w, h] = sealRect, o = use(P.layer); bind(sealT, 1); set(o, { A: 1, O: 2, R: [x + w * (1 - z) / 2, y + h * (1 - z) / 2, w * z, h * z], V: [0, 0, 1, 0], C, k: 1, soft: .1, wet: 0, fade: q, wob: 0, cell: [0, 0, 1, 1], kind: 2 }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
    snow(200, 60, [.013, .072, .012, .95], .12, fall * out, 1.0); snow(330, 16, [.040, .135, .02, .62], .85, fall * out, 1.25);
    gl.blendFuncSeparate(gl.DST_COLOR, gl.ZERO, gl.ZERO, gl.ONE); paper(1, 1); if (closing) { gl.blendFuncSeparate(gl.ZERO, gl.CONSTANT_ALPHA, gl.ZERO, gl.CONSTANT_ALPHA); gl.blendColor(0, 0, 0, 1 - closing); paper(0); }
  }
  this.stats = () => ({ shown, drawn, worst });
}

/** start(canvas, base, post) -> handle(message): the same protocol in a worker and in the page */
function start(canvas, m, post) {
  const p = new Painter(canvas, post), raf = root.requestAnimationFrame ? f => root.requestAnimationFrame(f) : f => setTimeout(() => f(performance.now()), 16); let last = 0, times = m.trace ? [] : null;
  const load = n => fetch(m.base + n).then(r => r.blob()).then(b => createImageBitmap(b, { premultiplyAlpha: 'none' })); Promise.all([load('opening-title.webp'), load('opening-order.webp')]).then(([a, b]) => p.title(a, b)).catch(() => post({ plain: 1 }));
  if (m.seal) p.seal(m.seal); const handle = d => { if (d.size) p.resize(...d.size); if (d.calm != null) p.calm(d.calm); if (d.k != null) p.progress(d.k, d.slow); if (d.hold != null) p.hold(d.hold); if (d.ready) p.ready(); if (d.go) p.go(); if (d.fail) p.fail(); if (d.close) p.close(); if (d.kill) p.kill(); if (d.stats) post({ stats: { ...p.stats(), times } }); }; handle(m);
  let beat = .016, was = 0, odd = 0; const loop = t => { if (p.dead()) return; raf(loop); beat += (Math.min(.1, (t - was) / 1000) - beat) * .06; was = t; if (beat > .021 && (odd ^= 1)) return;   // a machine in trouble gets every other picture: loading comes first
    const dt = last ? (t - last) / 1000 : .016; last = t; if (times) times.push(performance.timeOrigin + performance.now()); try { p.frame(Math.min(.05, Math.max(.001, dt))); } catch (e) { p.kill(); post({ error: String(e) }); } }; raf(loop); return handle;
}
if (typeof document === 'undefined') { let handle = null; root.onmessage = e => { if (handle) return handle(e.data); try { handle = start(e.data.canvas, e.data, m => root.postMessage(m)); } catch (x) { root.postMessage({ error: String(x) }); } }; }
else root.__openingStart = start;
})(self);
