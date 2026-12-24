// Runs houses-shot.mjs or houses-walk.mjs with an interiors_c.glb that is not published yet.
// MODELS=<dir with interiors_c.glb> tools/slot.sh node tools/interiors_c-test.mjs shot|walk <arguments of that tool>
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const [kind, ...rest] = process.argv.slice(2), dir = process.env.MODELS, launch = chromium.launch.bind(chromium);
chromium.launch = async o => { const b = await launch(o), page = b.newPage.bind(b); b.newPage = async q => { const p = await page(q); if (dir) await p.route('**/models/interiors_c.glb*', r => r.fulfill({ status: 200, contentType: 'model/gltf-binary', body: fs.readFileSync(`${dir}/interiors_c.glb`) })); return p; }; return b; };
process.argv = [process.argv[0], kind, ...rest]; await import(`./houses-${kind}.mjs`);
