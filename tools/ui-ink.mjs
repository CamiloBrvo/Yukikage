// Draws the ink of the interface (original, seeded): brush strokes, a wash, the seal, washi paper. White on transparent = used as CSS masks.
// node tools/ui-ink.mjs   -> src/ui/img/*.webp
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const b = await chromium.launch({ channel: 'chrome', headless: true });
try {
  const p = await b.newPage();
  const out = await p.evaluate(() => {
    let s = 7; const R = () => (s = s * 16807 % 2147483647) / 2147483647, sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
    const noise = () => { const k = Array.from({ length: 600 }, R); return x => { const i = Math.floor(x), f = x - i, t = f * f * (3 - 2 * f); return k[((i % 600) + 600) % 600] * (1 - t) + k[(((i + 1) % 600) + 600) % 600] * t; }; };
    const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; }, files = {}, save = (n, c, q = .9) => { files[n] = c.toDataURL('image/webp', q); };
    // one horizontal stroke made of bristles; pressure(t) = half width 0..1, dry(t) = share of bristles that have run out
    const stroke = (w, h, seed, pressure, dry, bend = .1) => { s = seed; const [c, g] = canvas(w, h), N = Math.round(h * 1.7), spine = noise(), img = g.createImageData(w, h), D = new Float32Array(w * h), edge = noise(), edge2 = noise();
      for (let n = 0; n < N; n++) { const v = (n + .5) / N * 2 - 1, load = R(), nz = noise(), nz2 = noise(), start = 4 + R() * R() * w * .012 + Math.abs(v) * w * .006, stop = w * (1 - (R() * .05 + Math.abs(v) * .03) * (dry(1) + .2)) - 4;
        for (let x = Math.floor(start); x < stop; x++) { const t = x / w, pr = pressure(t) * h * .5 * (1 + (edge(t * 14 + (v > 0 ? 90 : 0)) - .5) * .16 + (edge2(t * 60 + (v > 0 ? 200 : 0)) - .5) * .06), y = h / 2 + (spine(t * 3) - .5) * h * bend + v * pr, d = dry(t), a = 1 - sm(load - .12, load + .06, d * (1.15 + .5 * (nz(t * 40) - .5)) * (.75 + .5 * nz2(t * 9))); if (a <= 0) continue;
          const k = a * Math.min(1, (x - start) / 5) * Math.min(1, (stop - x) / 14), y0 = Math.floor(y), f = y - y0; for (const [yy, m] of [[y0 - 1, .35 * (1 - f)], [y0, 1 - f * .4], [y0 + 1, .6 + f * .4], [y0 + 2, .35 * f]]) if (yy >= 0 && yy < h) D[yy * w + x] = Math.min(1, D[yy * w + x] + k * m * .9); } }
      for (let i = 0; i < w * h; i++) { img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = 255; img.data[i * 4 + 3] = D[i] * 255; } g.putImageData(img, 0, 0); return c; };
    save('stroke', stroke(1600, 48, 11, t => (.22 + .5 * sm(0, .03, t)) * (1 - .55 * sm(.1, .95, t)) + .1 * Math.sin(t * 5), t => .12 + sm(.2, 1.05, t) * .9, .18));   // long and thin, runs dry at the end
    save('bar', stroke(900, 40, 23, t => .5 + .32 * sm(0, .04, t) - .28 * sm(.5, 1, t), t => .16 + .75 * sm(.4, 1.1, t), .1));                                         // health
    save('dab', stroke(520, 96, 37, t => .35 + .5 * sm(0, .1, t) - .22 * sm(.6, 1, t), t => .14 + .85 * sm(.3, 1.1, t), .05));                                      // menu selection
    // seal: a carved stone square, worn edges and pits
    { s = 5; const S = 256, [c, g] = canvas(S, S), e = [noise(), noise(), noise(), noise()], q = [noise(), noise()], im = g.createImageData(S, S); const cell = Array.from({ length: 26 }, () => [R() * S, R() * S, R() * R() * 5 + .8]);
      for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const m = 9, w = (k, u) => m + (e[k](u / 22) - .5) * 9 + (e[k](u / 6 + 50) - .5) * 4, d = Math.min(x - w(0, y), S - x - w(1, y), y - w(2, x), S - y - w(3, x)), cx = Math.max(0, 26 - Math.min(x, S - x)), cy = Math.max(0, 26 - Math.min(y, S - y)), r = 26 - Math.hypot(cx, cy) - 4; let a = Math.min(1, Math.max(0, Math.min(d, cx && cy ? r : 99) + .5)); for (const [px, py, pr] of cell) a *= sm(pr - 1, pr + 1, Math.hypot(x - px, y - py)); a *= .9 + .1 * q[0](x / 31 + q[1](y / 40) * 3); const i = (y * S + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = a * 255; } g.putImageData(im, 0, 0); save('seal', c); }
    // washi: fibres and soft clouds, opaque
    { s = 77; const W = 1024, [c, g] = canvas(W, W); g.fillStyle = '#dcdcd2'; g.fillRect(0, 0, W, W); for (let i = 0; i < 90; i++) { const x = R() * W, y = R() * W, r = 60 + R() * 200, l = R() > .5; for (const ox of [-W, 0, W]) for (const oy of [-W, 0, W]) { const d = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r); d.addColorStop(0, l ? 'rgba(244,245,240,.20)' : 'rgba(172,180,184,.13)'); d.addColorStop(1, 'rgba(200,200,200,0)'); g.fillStyle = d; g.fillRect(0, 0, W, W); } }
      for (let i = 0; i < 1500; i++) { let x = R() * W, y = R() * W, a = R() * 6.28; const n = 8 + R() * 26; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < n; k++) { a += (R() - .5) * .5; x += Math.cos(a) * 3; y += Math.sin(a) * 3; g.lineTo(x, y); } g.lineWidth = .4 + R() * .7; g.strokeStyle = R() > .45 ? 'rgba(255,255,250,.35)' : 'rgba(96,104,112,.12)'; g.stroke(); } save('washi', c, .8); }
    return files; });
  for (const [n, d] of Object.entries(out)) { fs.writeFileSync(`src/ui/img/${n}.webp`, Buffer.from(d.split(',')[1], 'base64')); console.log(n, (d.length * .75 / 1024).toFixed(0) + ' KB'); }
  await p.setViewportSize({ width: 1000, height: 520 }); await p.setContent(`<body style="background:#1b2c45;margin:20px">${['stroke', 'bar', 'dab', 'seal'].map(n => `<img src="${out[n]}" style="max-width:900px;display:block;margin:14px">`).join('')}`); await p.waitForTimeout(200); await p.screenshot({ path: 'docs/shots/ui_ink.jpg', type: 'jpeg' });
} finally { await b.close(); }
