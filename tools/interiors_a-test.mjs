// Runs houses-shot.mjs or houses-walk.mjs with an interiors_a.glb that is not published yet, and with the farm already in place of the dojo yard house.
// MODELS=<dir with interiors_a.glb> FARM=1 tools/slot.sh node tools/interiors_a-test.mjs shot|walk <arguments of that tool>
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const [kind, ...rest] = process.argv.slice(2), dir = process.env.MODELS, launch = chromium.launch.bind(chromium);
chromium.launch = async o => { const b = await launch(o), page = b.newPage.bind(b); b.newPage = async q => { const p = await page(q);
  if (dir) await p.route('**/models/interiors_a.glb*', r => r.fulfill({ status: 200, contentType: 'model/gltf-binary', body: fs.readFileSync(`${dir}/interiors_a.glb`) }));
  if (process.env.FARM) await p.route('**/layout.json*', async r => { const L = JSON.parse(fs.readFileSync('public/layout.json')), m = L.objects.minka_a; if (m.length > 3) m.splice(2, 1); await r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(L) }); });
  return p; }; return b; };
process.argv = [process.argv[0], kind, ...rest]; await import(`./houses-${kind}.mjs`);
