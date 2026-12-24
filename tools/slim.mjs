// node tools/slim.mjs <out folder> <name> [name ...]   Writes a lighter copy of public/models/<name>.glb: positions of still models are rounded to a grid of 1/4096 m
// (under .13 mm of movement, same grid everywhere so no seam opens), then everything is stored with meshopt. Attributes keep their types, so the game reads the file as before.
// Morphed or skinned meshes keep their exact positions. Run it last, after every Blender export.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }), [out, ...names] = process.argv.slice(2), G = 4096, SRC = process.env.SRC || 'public/models';
let A = 0, B = 0;
for (const n of names) {
  const f = `${SRC}/${n}.glb`, doc = await io.read(f), root = doc.getRoot(), seen = new Set(), touched = new Set();
  for (const m of root.listMeshes()) for (const p of m.listPrimitives()) {
    const a = p.getAttribute('POSITION'); if (!a || seen.has(a) || p.getAttribute('JOINTS_0') || p.listTargets().length) continue; seen.add(a);
    const s = a.getArray(); if (!(s instanceof Float32Array)) continue; const o = new Float32Array(s.length); for (let i = 0; i < s.length; i++) o[i] = Math.round(s[i] * G) / G; a.setArray(o);
    touched.add(a);
  }
  // slivers flattened by the rounding draw nothing: drop them
  const doneIdx = new Set(); for (const m of root.listMeshes()) for (const p of m.listPrimitives()) { const a = p.getAttribute('POSITION'), I = p.getIndices(); if (!I || !touched.has(a) || doneIdx.has(I) || p.getMode() !== 4) continue; doneIdx.add(I);
    const x = I.getArray(), P = a.getArray(), k = []; for (let i = 0; i < x.length; i += 3) { const q = x[i] * 3, r = x[i + 1] * 3, s = x[i + 2] * 3, ax = P[r] - P[q], ay = P[r + 1] - P[q + 1], az = P[r + 2] - P[q + 2], bx = P[s] - P[q], by = P[s + 1] - P[q + 1], bz = P[s + 2] - P[q + 2]; if (Math.hypot(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx) > 1e-9) k.push(x[i], x[i + 1], x[i + 2]); }
    if (k.length && k.length < x.length) I.setArray(new x.constructor(k)); }
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  await io.write(`${out}/${n}.glb`, doc); const a = fs.statSync(f).size, b = fs.statSync(`${out}/${n}.glb`).size; A += a; B += b;
  console.log(n.padEnd(16), (a / 1e6).toFixed(2), '->', (b / 1e6).toFixed(2), 'MB');
}
console.log('total', (A / 1e6).toFixed(1), '->', (B / 1e6).toFixed(1), 'MB');
