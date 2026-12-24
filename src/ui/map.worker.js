// The survey of the valley and the painting of the map tiles, away from the frame. In: { N, S, water, layout }, then the field in pieces { part, at }, then { l, i, j } for each tile.
import { InkMap, TILE_PX, scaleOf, fog } from './map.js';
let ink = null, W = null, f = null;
const picture = c => c.transferToImageBitmap();
onmessage = ({ data: d }) => {
  if (d.layout) { W = d; f = new Float32Array(d.N * d.N * 4); return; }
  if (d.part) {
    f.set(d.part, d.at); if (d.at + d.part.length < f.length) return; const { N, S, layout, water } = W, sample = (x, z, c = 0) => { const u = Math.min(Math.max((x / S + .5) * (N - 1), 0), N - 1.001), v = Math.min(Math.max((z / S + .5) * (N - 1), 0), N - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = (j * N + i) * 4 + c; return (f[k] * (1 - a) + f[k + 4] * a) * (1 - b) + (f[k + N * 4] * (1 - a) + f[k + N * 4 + 4] * a) * b; };
    const t = performance.now(); ink = new InkMap({ S, layout, water, sample }); ink.finish(); const m = fog(ink), base = picture(ink.base), over = picture(ink.over); ink.base = ink.over = null; postMessage({ ready: true, base, over, bs: ink.bs, ps: ink.ps, fog: m, ms: performance.now() - t }, [base, over, m.n.buffer, m.edge.buffer, m.up.buffer]); return;
  }
  const s = scaleOf(d.l), w = TILE_PX / s, c = new OffscreenCanvas(TILE_PX, TILE_PX); ink.paint(c.getContext('2d'), d.i * w - ink.half, d.j * w - ink.half, w, s); const p = picture(c); postMessage({ l: d.l, i: d.i, j: d.j, p }, [p]);
};
