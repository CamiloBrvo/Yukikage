// The opening picture alone, without the game: tools/slot.sh node tools/opening-lab.mjs <folder> <share,share,...> [SIZE=1280x720] [DPR=1] [CALM=1]
import { chromium } from 'playwright-core';
const [dir, list = '.05,.3,.6,.9,1'] = process.argv.slice(2), sizes = (process.env.SIZE || '1280x720').split(',');
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try { for (const size of sizes) { const [width, height] = size.split('x').map(Number), c = await b.newContext({ viewport: { width, height }, deviceScaleFactor: +(process.env.DPR || 1), reducedMotion: process.env.CALM ? 'reduce' : null }), p = await c.newPage(); p.on('console', m => /error|warn/.test(m.type()) && !/Failed to load/.test(m.text()) && console.log(m.text().slice(0, 1500)));
  await p.route('**/src/main.js', r => r.abort()); await p.addInitScript(() => addEventListener('error', e => e.stopImmediatePropagation(), true)); await p.goto('http://localhost:5190/'); await p.waitForTimeout(300);
  for (const k of list.split(',')) { await p.evaluate(k => { __opening.send({ hold: k }); }, +k); await p.waitForTimeout(1100); await p.screenshot({ path: `${dir}/${size}-${k}.jpg`, type: 'jpeg', quality: 90 }); }
  await p.evaluate(() => __opening.send({ stats: 1 })); await p.waitForTimeout(100); console.log(size, JSON.stringify(await p.evaluate(() => ({ ...__opening.last, fcp: performance.getEntriesByName('first-contentful-paint')[0]?.startTime })))); await c.close(); } } finally { await b.close(); }
