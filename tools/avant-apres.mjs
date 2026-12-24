// Labelled before/after sheets: node tools/avant-apres.mjs <folder with NN-avant.jpg, NN-apres.jpg, legendes.json>
import fs from 'node:fs'; import { chromium } from 'playwright-core';
const dir = process.argv[2], L = JSON.parse(fs.readFileSync(dir + '/legendes.json')), src = f => 'data:image/jpeg;base64,' + fs.readFileSync(`${dir}/${f}.jpg`).toString('base64');
const b = await chromium.launch({ channel: 'chrome', headless: true }), p = await b.newPage({ viewport: { width: 2000, height: 640 } });
for (const { n, titre } of L) {
  await p.setContent(`<style>body{margin:0;background:#12161d;font:600 26px "Hiragino Mincho ProN",Georgia,serif;color:#f1ece0}h2{font-size:26px;margin:0;padding:16px 8px 10px}.r{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:0 8px 8px}figure{margin:0;position:relative}img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}b{position:absolute;left:14px;top:12px;background:#12161dd9;padding:5px 16px}b.n{background:#b3261a}</style><h2></h2><div class=r><figure><img src="${src(n + '-avant')}"><b>Avant</b></figure><figure><img src="${src(n + '-apres')}"><b class=n>Après</b></figure></div>`);
  await p.evaluate(t => { document.querySelector('h2').textContent = t; }, titre); await p.waitForTimeout(250); await p.screenshot({ path: `${dir}/planche-${n}.jpg`, type: 'jpeg', quality: 88, fullPage: true });
}
await b.close();
