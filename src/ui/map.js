// The paper map: the valley drawn in ink from the height field, revealed where the hero has walked.
import { Save } from './save.js';
const PX = 1100, R = 222, S = PX / (2 * R), X = x => (x + R) * S;
/** world x or z -> share of the sheet 0..1 */
export const onSheet = v => (v + R) / (2 * R);
const seeded = s => () => (s = s * 16807 % 2147483647) / 2147483647, mix = (a, b, t) => a + (b - a) * t, cl = x => Math.min(1, Math.max(0, x));
export class Sheet {
  constructor(G) { this.G = G; this.canvas = document.createElement('canvas'); this.canvas.width = this.canvas.height = PX; this.ink = null; }
  build() {
    const W = this.G.world, c = document.createElement('canvas'); c.width = c.height = PX; const g = c.getContext('2d'), im = g.createImageData(PX, PX), d = im.data, H = new Float32Array(PX * PX), rnd = seeded(9);
    for (let j = 0; j < PX; j++) for (let i = 0; i < PX; i++) H[j * PX + i] = W.sample((i + .5) / S - R, (j + .5) / S - R, 0);
    for (let j = 0; j < PX; j++) for (let i = 0; i < PX; i++) {
      const k = j * PX + i, h = H[k], hx = H[k + (i < PX - 1 ? 1 : 0)] - H[k - (i ? 1 : 0)], hz = H[k + (j < PX - 1 ? PX : 0)] - H[k - (j ? PX : 0)], x = (i + .5) / S - R, z = (j + .5) / S - R; let r = 28, gg = 38, b = 52, a = 0;
      if (h < W.water) { const t = cl((W.water - h) / 3.4); r = mix(96, 44, t); gg = mix(132, 78, t); b = mix(164, 118, t); a = mix(.34, .74, t); if (h > -.32) { r = 28; gg = 42; b = 62; a = .8; } }
      else { a = cl((hx + hz) * .2 * S * .5) * .5; const lv = 7, f = h / lv - Math.floor(h / lv), sl = Math.hypot(hx, hz) / 2 / lv; if (h > 5 && f < sl * 1.15) a = Math.max(a, .26); const p = W.sample(x, z, 1); if (p > .35) { r = 122; gg = 92; b = 62; a = Math.max(a * .4, cl((p - .35) * 3) * .42); } }
      const e = Math.hypot(x, z); a *= 1 - cl((e - 196) / 26); d[k * 4] = r; d[k * 4 + 1] = gg; d[k * 4 + 2] = b; d[k * 4 + 3] = a * 255; }
    g.putImageData(im, 0, 0); const O = W.layout.objects, each = (re, fn) => { for (const n in O) if (re.test(n)) for (const o of O[n]) if (Math.hypot(o[0], o[2]) < 200) fn(o, n); };
    g.lineCap = 'round'; g.strokeStyle = 'rgba(34,48,58,.62)'; each(/pine|cedar/, ([x, , z]) => { if (rnd() > .42) return; const px = X(x), py = X(z), h = 5 + rnd() * 4; g.lineWidth = 1.1; g.beginPath(); g.moveTo(px, py); g.lineTo(px, py - h); g.moveTo(px - h * .38, py - h * .25); g.lineTo(px, py - h * .75); g.lineTo(px + h * .38, py - h * .25); g.stroke(); });
    g.strokeStyle = 'rgba(52,72,62,.6)'; each(/bamboo/, ([x, , z]) => { const px = X(x), py = X(z); g.lineWidth = 1; g.beginPath(); g.moveTo(px, py); g.lineTo(px + (rnd() - .5) * 2, py - 6 - rnd() * 3); g.stroke(); });
    const SIZE = { machiya_a: [7, 9], machiya_b: [9, 8], machiya_c: [5.5, 9], minka_a: [11, 8], teahouse_a: [9, 8], storehouse_a: [5, 6.5], hall_a: [15, 11], gate_a: [11, 6], pagoda_a: [10, 10], belltower_a: [5, 5], shrine_well: [5, 5], tent_a: [3.6, 3.6] };
    each(/./, ([x, , z, ry = 0], n) => { const q = SIZE[n]; if (!q) return; const red = /gate_a|shrine|pagoda/.test(n), w = q[0] * S, h = q[1] * S; g.save(); g.translate(X(x), X(z)); g.rotate(-ry); g.fillStyle = red ? '#a83222' : '#2b3747'; g.fillRect(-w / 2, -h / 2, w, h); g.strokeStyle = 'rgba(228,228,218,.75)'; g.lineWidth = 1.2; g.beginPath(); if (n === 'pagoda_a') { g.strokeRect(-w * .3, -h * .3, w * .6, h * .6); g.moveTo(0, 0); g.lineTo(0, .1); } else { g.moveTo(-w / 2, 0); g.lineTo(w / 2, 0); } g.stroke(); g.restore(); });
    g.strokeStyle = '#a83222'; g.lineWidth = 3; each(/bridge_/, ([x, , z, ry = 0], n) => { const l = (n === 'bridge_koi' ? 4.5 : 3.1) * S, a = Math.sin(ry) * l, b = Math.cos(ry) * l; g.beginPath(); g.moveTo(X(x) - a, X(z) - b); g.lineTo(X(x) + a, X(z) + b); g.stroke(); });
    each(/^torii/, ([x, , z], n) => { const u = n === 'torii_a' ? 7 : 4.5, px = X(x), py = X(z); g.lineWidth = u * .3; g.beginPath(); g.moveTo(px - u, py - u); g.lineTo(px + u, py - u); g.moveTo(px - u * .6, py - u); g.lineTo(px - u * .6, py + u * .5); g.moveTo(px + u * .6, py - u); g.lineTo(px + u * .6, py + u * .5); g.stroke(); });
    each(/^pavilion/, ([x, , z]) => { const px = X(x), py = X(z), r = 7 * S; g.fillStyle = '#a83222'; g.beginPath(); for (let i = 0; i < 8; i++) { const a = (i + .5) * Math.PI / 4; g.lineTo(px + Math.cos(a) * r, py + Math.sin(a) * r); } g.fill(); g.strokeStyle = 'rgba(228,228,218,.8)'; g.lineWidth = 1; for (let i = 0; i < 8; i++) { const a = (i + .5) * Math.PI / 4; g.beginPath(); g.moveTo(px, py); g.lineTo(px + Math.cos(a) * r, py + Math.sin(a) * r); g.stroke(); } });
    this.ink = c;
  }
  /** redraws the sheet with what is known now */
  draw(save) {
    if (!this.ink) this.build(); const g = this.canvas.getContext('2d'); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, PX, PX); const spot = (x, z, r) => { const px = X(x), py = X(z), q = r * S, a = g.createRadialGradient(px, py, 0, px, py, q); a.addColorStop(0, '#000'); a.addColorStop(.55, 'rgba(0,0,0,.85)'); a.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = a; g.fillRect(px - q, py - q, 2 * q, 2 * q); };
    for (const c of save.walked) spot(...Save.centre(c), 30); for (const r of this.G.world.layout.regions ?? []) if (save.has('seen', r.id)) spot(r.x, r.z, r.r * 1.35 + 8);
    g.globalCompositeOperation = 'source-in'; g.drawImage(this.ink, 0, 0); g.globalCompositeOperation = 'destination-over'; g.globalAlpha = .17; g.drawImage(this.ink, 0, 0); g.globalAlpha = 1;
  }
}
