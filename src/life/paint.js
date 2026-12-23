// Colour variants of a painted model: the atlas (and the vertex tints) go through a colour function once, then are shared by every copy.
import * as THREE from 'three';
const toS = c => c <= .0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - .055, toL = c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4, cl = v => v < 0 ? 0 : v > 1 ? 1 : v, done = new Map();
/** key: name of the variant ; own: the texture belongs to this model and may change ; fn(r, g, b) -> [r, g, b] in sRGB 0..1 ; tints: also the vertex colours */
export function repaint(mesh, key, own, fn, tints = false) {
  if (tints) { const id = key + mesh.geometry.uuid; if (!done.has(id)) { const g = mesh.geometry.clone(), c = g.attributes.color; if (c) { const a = new Float32Array(c.count * 3); for (let i = 0; i < c.count; i++) fn(toS(c.getX(i)), toS(c.getY(i)), toS(c.getZ(i))).forEach((v, j) => { a[i * 3 + j] = toL(cl(v)); }); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); } done.set(id, g); } mesh.geometry = done.get(id); }
  const o = mesh.material.map, im = o?.image; if (!own || !im) return; const id = key + mesh.material.uuid; if (!done.has(id)) {
    const cv = document.createElement('canvas'); cv.width = im.width; cv.height = im.height; const x = cv.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const D = x.getImageData(0, 0, cv.width, cv.height), p = D.data, memo = new Map();
    for (let i = 0; i < p.length; i += 4) { const k = (p[i] >> 2) << 12 | (p[i + 1] >> 2) << 6 | p[i + 2] >> 2; let v = memo.get(k); if (!v) memo.set(k, v = fn(p[i] / 255, p[i + 1] / 255, p[i + 2] / 255).map((c, j) => c * 255 - p[i + j])); p[i] += v[0]; p[i + 1] += v[1]; p[i + 2] += v[2]; }
    x.putImageData(D, 0, 0); const t = new THREE.CanvasTexture(cv); t.flipY = o.flipY; t.colorSpace = o.colorSpace; t.wrapS = o.wrapS; t.wrapT = o.wrapT; t.channel = o.channel; t.anisotropy = 4; const m = mesh.material.clone(); m.name = mesh.material.name; m.map = t; done.set(id, m); }
  mesh.material = done.get(id);
}
/** moves the hues near `from` (degrees, +- width) to `to`, times saturation and value */
export function hueShift(from, width, to, ks = 1, kv = 1) {
  return (r, g, b) => { const M = Math.max(r, g, b), m = Math.min(r, g, b), d = M - m, s = M ? d / M : 0; if (s < .06) return [r, g, b]; let h = (M === r ? (g - b) / d : M === g ? 2 + (b - r) / d : 4 + (r - g) / d) * 60; const off = Math.abs(((h - from + 540) % 360) - 180); const w = cl((width - off) / 8) * cl((s - .06) / .08); if (!w) return [r, g, b];
    const S = cl(s * ks), Vv = cl(M * kv), f = k => { const q = (k + to / 60) % 6; return Vv - Vv * S * Math.max(0, Math.min(q, 4 - q, 1)); }; return [r + (f(5) - r) * w, g + (f(3) - g) * w, b + (f(1) - b) * w]; };
}
