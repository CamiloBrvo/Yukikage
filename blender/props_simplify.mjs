// node blender/props_simplify.mjs in.glb out.glb [error in mm] [most triangles per LOD0, reached by letting the error grow up to 3x]   last step after blender/props.py: drops the triangles that do not change the picture
// (attribute-aware: silhouette, normals, colours and texture coordinates are kept), stores normals in 8 bits. LOD1 and collision are left alone.
import { NodeIO, PropertyType } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptSimplifier as M } from 'meshoptimizer'; import fs from 'node:fs';
const [inp, out, mm = '1.2', cap = '1e9'] = process.argv.slice(2); await M.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), doc = await io.read(inp), rows = [];
function reduce(p, err) {
    const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), C = p.getAttribute('COLOR_0'), U = p.getAttribute('TEXCOORD_0'), cnt = P.getCount(); let ix = p.getIndices() ? new Uint32Array(p.getIndices().getArray()) : Uint32Array.from({ length: cnt }, (_, i) => i); const was = ix.length / 3;
    if (C && N) {       // weld corners that differ by less than the eye sees (occlusion is baked per corner)
      const H = new Map(), to = new Uint32Array(cnt), pa = P.getArray(), na = N.getArray(), ca = C.getArray(), ua = U?.getArray(), ns = N.getElementSize(), cs = C.getElementSize(), nk = 1 / 32767;
      for (let i = 0; i < cnt; i++) {
        const key = `${Math.round(pa[i * 3] * 2e4)},${Math.round(pa[i * 3 + 1] * 2e4)},${Math.round(pa[i * 3 + 2] * 2e4)}`; let L = H.get(key); if (!L) H.set(key, L = []); let hit = -1;
        for (const j of L) { let d = 0, e = 0; for (let q = 0; q < 3; q++) { d += na[i * ns + q] * na[j * ns + q] * nk * nk; const x = ca[i * cs + q], y = ca[j * cs + q]; e = Math.max(e, Math.abs(x - y) / (.12 + Math.max(x, y))); } if (d > .985 && e < .09 && (!ua || Math.abs(ua[i * 2] - ua[j * 2]) + Math.abs(ua[i * 2 + 1] - ua[j * 2 + 1]) < 4e-3)) { hit = j; break; } }
        if (hit < 0) L.push(i); to[i] = hit < 0 ? i : hit;
      }
      ix = ix.map(i => to[i]);
    }
    if (err && C && N && ix.length > 300) {
      const k = 8, at = new Float32Array(cnt * k), n3 = [], c = [], u = []; for (let i = 0; i < cnt; i++) { N.getElement(i, n3); C.getElement(i, c); U?.getElement(i, u); at.set([n3[0], n3[1], n3[2], c[0], c[1], c[2], u[0] ?? 0, u[1] ?? 0], i * k); }
      const w = .006, r = M.simplifyWithAttributes(ix, new Float32Array(P.getArray()), 3, at, k, [w, w, w, w * .7, w * .7, w * .7, w * .8, w * .8], null, Math.floor(ix.length / 3 * .3) * 3, err, ['ErrorAbsolute']); ix = r[0];
    }
    return { ix, cnt, was };
}
for (const top of doc.getRoot().listScenes()[0].listChildren()) {
  const nm = top.getName(), lod0 = !/_(lod\d|col)$/.test(nm); let a = 0, b = 0, err = +mm / 1000;
  for (let q = 0; lod0 && q < 5; q++, err *= 1.25) { let t = 0; top.traverse(n => { for (const p of n.getMesh()?.listPrimitives() ?? []) t += reduce(p, err)?.ix.length / 3 || 0; }); if (t <= +cap || q === 4) break; }
  top.traverse(n => { for (const p of n.getMesh()?.listPrimitives() ?? []) {
    const R = reduce(p, lod0 ? err : 0); if (!R) continue; const { ix, cnt } = R; a += R.was;
    b += ix.length / 3; const map = new Int32Array(cnt).fill(-1); let m = 0; const id = new Uint32Array(ix.length); for (let i = 0; i < ix.length; i++) { if (map[ix[i]] < 0) map[ix[i]] = m++; id[i] = map[ix[i]]; }
    for (const s of p.listSemantics()) { const A = p.getAttribute(s), sz = A.getElementSize(), S = A.getArray(), eight = s === 'NORMAL' && S instanceof Int16Array, D = eight ? new Int8Array(m * sz) : new S.constructor(m * sz); for (let i = 0; i < cnt; i++) if (map[i] >= 0) for (let j = 0; j < sz; j++) D[map[i] * sz + j] = eight ? Math.round(S[i * sz + j] / 32767 * 127) : S[i * sz + j]; p.setAttribute(s, A.clone().setArray(D)); }
    const I = p.getIndices() ? p.getIndices().clone() : doc.createAccessor().setType('SCALAR').setBuffer(doc.getRoot().listBuffers()[0]); p.setIndices(I.setArray(m < 65535 ? Uint16Array.from(id) : id)); } });
  if (lod0) rows.push([nm, a, b]);
}
for (const x of doc.getRoot().listAccessors()) if (!x.listParents().some(q => q.propertyType !== PropertyType.ROOT)) x.dispose();
// packed attributes, opened again by unpack() in src/core/world.js: colour = v^2 * pack.color (8 bits), uv = (2v - 1) * pack.uv (16 bits)
const acc = s => new Set(doc.getRoot().listMeshes().flatMap(m => m.listPrimitives().map(p => p.getAttribute(s)).filter(Boolean))), uvs = acc('TEXCOORD_0'), cols = acc('COLOR_0'), top = (S, cap) => { let m = 1e-6; for (const A of S) for (const v of A.getArray()) m = Math.max(m, Math.abs(v)); return Math.min(m, cap); }, pack = { color: top(cols, 3.4), uv: top(uvs, 1e6) };
for (const A of cols) A.setArray(Uint8Array.from(A.getArray(), v => Math.round(Math.sqrt(Math.min(1, v / pack.color)) * 255))).setNormalized(true);
for (const A of uvs) A.setArray(Uint16Array.from(A.getArray(), v => Math.round((v / pack.uv * .5 + .5) * 65535))).setNormalized(true);
const as = doc.getRoot().getAsset(); as.extras = { ...as.extras, pack: 1, ...pack };
fs.mkdirSync(out.replace(/[^/]*$/, '') || '.', { recursive: true }); await io.write(out, doc); console.log(rows.map(r => `${r[0]} ${r[1]}>${r[2]}`).join('  ')); console.log(`${rows.reduce((s, r) => s + r[1], 0)} > ${rows.reduce((s, r) => s + r[2], 0)} tris, ${(fs.statSync(out).size / 1e6).toFixed(2)} MB`);
