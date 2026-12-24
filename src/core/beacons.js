// The lit windows of far places: what guides a walker at night. Called by terrain.js once the models are loaded.
import * as THREE from 'three';
import { U, NOISE, ATMO, AREA } from '../render/materials.js';
const pick = (...n) => Object.fromEntries(n.filter(k => U[k]).map(k => [k, U[k]]));

/** windows that guide at night: beyond the lamp map (AREA) the paper windows of these places stay dark, so a second skin of their own triangles glows there. Built once, when the models are loaded */
const LIT = /^(gassho_[ab]|castle_keep_a|castle_turret_a|castle_gate_a|bathhouse_a|watermill_a)$/;
export function buildBeacons(W, root) {
  const mat = new THREE.ShaderMaterial({ uniforms: { ...pick('uNight', 'uDim', 'uFogCol', 'uFogHi', 'uFogSun', 'uFogP', 'uSunDir'), uAreaC: U.uAreaC ?? { value: new THREE.Vector2() } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8,
    vertexShader: `uniform float uNight, uDim; varying float vK; varying vec3 vP; uniform vec2 uAreaC; void main(){ vec4 w = instanceMatrix*vec4(position,1.); vec3 n = normalize(mat3(instanceMatrix)*normal), c = instanceMatrix[3].xyz; float d = length(w.xyz-cameraPosition); w.xyz += n*(.02+d*.0012); vP = w.xyz; vec2 a = abs(c.xz-uAreaC)-${(AREA / 2 - 6).toFixed(1)}; float far = smoothstep(-8.,2.,max(a.x,a.y)); vK = smoothstep(.12,.7,max(uNight,uDim))*max(far*mix(.75,1.5,smoothstep(40.,220.,d)), smoothstep(110.,220.,d)*.9); gl_Position = projectionMatrix*viewMatrix*w; if (vK < .01) gl_Position = vec4(2.,2.,2.,1.); }`,
    fragmentShader: `varying float vK; varying vec3 vP; ${NOISE}${ATMO} void main(){ vec4 fg = fogAt(vP); gl_FragColor = vec4(vec3(1.,.50,.17)*2.1*vK*(1.-fg.a*.75), 1.); }` }); mat.name = 'far_windows';
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(); let count = 0;
  for (const name of Object.keys(W.lib)) { if (!LIT.test(name)) continue; const P = [], N = [];
    for (const { geometry: g, name: k } of W.lib[name].lods.at(-1)) { if (!/^(glow_paper|shoji)$/.test(k)) continue; const p = g.attributes.position, I = g.index, m = I ? I.count : p.count, at = (v, i) => v.fromBufferAttribute(p, I ? I.getX(i) : i);
      for (let i = 0; i < m; i += 3) { at(a, i); at(b, i + 1); at(c, i + 2); n.copy(b).sub(a).cross(c.clone().sub(a)); const A = n.length() / 2; if (A < .01) continue; n.normalize(); if (Math.abs(n.y) > .25) continue; for (const v of [a, b, c]) { P.push(v.x, v.y, v.z); N.push(n.x, n.y, n.z); } } }
    const objs = W.objects.filter(o => o.name === name); if (!P.length || !objs.length) continue; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
    const M = new THREE.InstancedMesh(g, mat, objs.length); objs.forEach((o, i) => M.setMatrixAt(i, o.matrix)); M.computeBoundingSphere(); M.renderOrder = 12; M.name = 'far_windows'; root.add(M); count += P.length / 9; }
  W.beacons = mat; return count;
}
