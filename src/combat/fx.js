// Everything that flashes in a fight: sword ribbons, sparks, straw and wood bits, snow puffs, vermilion ink, glints. One draw call for all particles, one per ribbon.
import * as THREE from 'three';
import { U } from '../render/materials.js';
import { V, rand, clamp } from './util.js';
const MAX = 420, ROWS = 56, SPARK = 0, BIT = 1, PUFF = 2, DROP = 3, GLINT = 4, RING = 5, INK = 6;

/** a thin sheet of light left behind by the outer part of a blade */
class Ribbon {
  constructor(scene) {
    this.rows = []; this.life = .17; const g = this.g = new THREE.BufferGeometry(), idx = []; this.pos = new Float32Array(ROWS * 6); this.uv = new Float32Array(ROWS * 4); for (let i = 0; i < ROWS - 1; i++) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3);
    g.setIndex(idx); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('uv', new THREE.BufferAttribute(this.uv, 2).setUsage(THREE.DynamicDrawUsage)); g.setDrawRange(0, 0);
    this.color = { value: new THREE.Color() }; this.u = { uC: this.color, uK: { value: 1 } }; this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: 'varying vec2 q; void main(){ q = uv; gl_Position = projectionMatrix*viewMatrix*vec4(position,1.); }',
      // q.x: 1 fresh .. 0 gone ; q.y: 0 inner .. 1 tip
      fragmentShader: 'uniform vec3 uC; uniform float uK; varying vec2 q; void main(){ float t = clamp(q.x, 0., 1.), y = clamp(q.y, 0., 1.), edge = 1. - smoothstep(.965, 1., y), w = pow(y, 2.4)*edge, line = smoothstep(.90, .97, y)*edge; // clamped: samples outside a thin edge would be NaN (black dots)\n float a = (w*w*.34 + line*.5)*t*t*uK*(1.-smoothstep(.05,.2,fwidth(q.y))); // seen edge-on it would break into dashes\n vec3 c = mix(uC, vec3(1.), line*.55 + .15); gl_FragColor = vec4(c*a*1.15, a*.62); }' }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 30; this.mesh.visible = false; scene.add(this.mesh);
  }
  set(r, g, b, k = 1) { this.color.value.setRGB(r, g, b); this.u.uK.value = k; }
  push(segs, dt) { for (const s of segs) this.rows.unshift({ a: s.a.clone().lerp(s.b, .38), b: s.b.clone(), t: (1 - s.k) * dt }); if (this.rows.length > ROWS) this.rows.length = ROWS; }
  update(dt) {
    for (const r of this.rows) r.t += dt; while (this.rows.length && this.rows.at(-1).t > this.life) this.rows.pop(); const n = this.rows.length; this.mesh.visible = n > 1; if (n < 2) return;
    this.rows.forEach((r, i) => { r.a.toArray(this.pos, i * 6); r.b.toArray(this.pos, i * 6 + 3); const k = 1 - r.t / this.life; this.uv.set([k, 0, k, 1], i * 4); }); this.g.attributes.position.needsUpdate = this.g.attributes.uv.needsUpdate = true; this.g.setDrawRange(0, (n - 1) * 6);
  }
}

export class FX {
  constructor(G) {
    this.G = G; this.list = []; this.ribbons = []; const q = new THREE.PlaneGeometry(2, 2), g = this.g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); const at = (n, s) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(MAX * s), s).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; };
    this.aP = at('iP', 3); this.aV = at('iV', 3); this.aD = at('iD', 4); this.aC = at('iC', 4); g.instanceCount = 0;
    this.lit = { value: new THREE.Color(1, 1, 1) };
    const m = new THREE.ShaderMaterial({ uniforms: { uLit: this.lit }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: /* glsl */`attribute vec3 iP, iV; attribute vec4 iD, iC; varying vec2 q; varying vec4 vC; varying vec3 vK; // iD: kind, size, life 0..1, seed
        void main(){ q = position.xy; vC = iC; vK = iD.xzw; float k = iD.x, s = iD.y, t = iD.z; vec3 vp = (viewMatrix*vec4(iP,1.)).xyz, vv = (viewMatrix*vec4(iV,0.)).xyz; vec2 ax = length(vv.xy) > 1e-4 ? normalize(vv.xy) : vec2(1.,0.), p;
          if (k < .5) { float l = s*(1.+length(vv.xy)*1.1); p = ax*q.x*l + vec2(-ax.y,ax.x)*q.y*s*.34; }
          else if (k < 1.5) { float a = iD.w*6.3 + t*(4.+iD.w*7.)*(iD.w > .5 ? 1. : -1.); vec2 e = vec2(cos(a), sin(a)); p = e*q.x*s*(.35+.65*abs(cos(a*1.7))) + vec2(-e.y,e.x)*q.y*s*.13; }
          else if (k < 2.5) p = q*s*(.45+1.1*sqrt(t));
          else if (k < 3.5) { float l = s*(1.+length(vv.xy)*.38); p = ax*q.x*l + vec2(-ax.y,ax.x)*q.y*s*(1.-.4*t); }
          else if (k < 4.5) { float a = iD.w*.5 + t*.5; p = mat2(cos(a),sin(a),-sin(a),cos(a))*q*s*sin(3.1416*min(1.,.25+t*.75)); }
          else if (k < 5.5) p = q*s*(.25+1.*(1.-pow(1.-t,3.)));
          else p = ax*q.x*s*(.75+.35*(1.-pow(1.-t,4.))) + vec2(-ax.y,ax.x)*q.y*s*.5;
          vp.xy += p; if (k > 3.5) vp.z += .3; gl_Position = projectionMatrix*vec4(vp,1.); }`,
      fragmentShader: /* glsl */`uniform vec3 uLit; varying vec2 q; varying vec4 vC; varying vec3 vK;
        float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); } float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
        void main(){ float k = vK.x, t = vK.y, r = length(q), a; vec3 c = vC.rgb; float solid = 1.;
          if (k < .5) { a = (1.-smoothstep(.0,1.,abs(q.y)))*(1.-smoothstep(.2,1.,abs(q.x)))*(1.-t*t); solid = 0.; }
          else if (k < 1.5) { a = smoothstep(1.,.8,abs(q.y))*smoothstep(1.,.92,abs(q.x))*(1.-smoothstep(.7,1.,t)); c *= uLit; }
          else if (k < 2.5) { a = pow(max(0.,1.-r),1.6)*(1.-t)*(1.-t); c *= uLit; }
          else if (k < 3.5) { a = smoothstep(1.,.72,r)*(1.-smoothstep(.6,1.,t)); c *= uLit*.75+.12; }
          else if (k < 4.5) { vec2 z = abs(q); float s = max(0.,1.-r); a = (exp(-z.y*26.)*s*s + exp(-z.x*26.)*s*s + exp(-r*r*34.)); a *= smoothstep(1.,.7,r); solid = 0.; }
          else if (k < 5.5) { float w = .075*(1.-t)+.012; a = smoothstep(w,0.,abs(r-.82))*(1.-t)*(1.-t); solid = 0.; }
          else { // one stroke of a loaded brush: a crescent, dry at the end, that breaks up as it goes
            float s = vK.z*37., y = q.y*1.25 + (q.x*q.x-.35)*.62, x = q.x*.5+.5; float w = .22*pow(max(0.,sin(3.1416*pow(x,.62))),.75); w *= .78+.44*n(vec2(q.x*5.+s, s)); float e = w - abs(y);
            float hair = n(vec2(q.x*3.+s, q.y*30.+s)); float dry = smoothstep(.30,1.02,x)*.8 + t*1.15; a = smoothstep(0.,.045,e)*smoothstep(dry-.25,dry+.05,hair+.28); 
            vec2 g = q*vec2(6.,5.)+s, i = floor(g), o = vec2(h(i),h(i+7.)); float dr = h(i+3.); a = max(a, step(.80,dr)*smoothstep(.17*dr,.12*dr,length(fract(g)-.25-.5*o))*step(r,.92)*(1.-smoothstep(.35,.9,t))); a *= 1.-smoothstep(.55,1.,t); c *= uLit*.75+.12; c *= .8+.35*hair; }
          a *= vC.a; if (a < .004) discard; gl_FragColor = vec4(c*a, a*solid); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 31; this.mesh.visible = false; G.scene.add(this.mesh);
  }
  ribbon() { const r = new Ribbon(this.G.scene); this.ribbons.push(r); return r; }
  add(kind, p, v, size, life, color, o = {}) { if (this.list.length >= MAX) this.list.shift(); this.list.push({ kind, p: p.clone(), v: v.clone(), size, life, t: 0, c: color, g: 0, drag: 1.5, seed: Math.random(), floor: -1e9, ...o }); }
  fan(dir, spread, a, b) { return V(rand(-1, 1), rand(-1, 1), rand(-1, 1)).normalize().multiplyScalar(spread).add(dir).normalize().multiplyScalar(rand(a, b)); }

  sparks(p, dir, n = 16, k = 1) { for (let i = 0; i < n; i++) { const h = Math.random(); this.add(SPARK, p, this.fan(dir, 1, 2, 7.5 * k), rand(.012, .024), rand(.14, .42), [9, 4.2 + h * 2.4, 1.2 + h * 1.6, 1], { g: 11, drag: 2.5 }); } this.add(GLINT, p, V(), .34 * k, .13, [5, 4.2, 3, .9]); }
  /** steel on steel: sparks born along the contact, thrown where the edge was going */
  slide(p, segs, dir, n = 16) { const s = segs.at(-1), q = segs[0], go = V().subVectors(s.b, q.b); if (go.lengthSq() > 1e-4) go.normalize().multiplyScalar(.8).add(dir); else go.copy(dir); const t = clamp(p.distanceTo(s.a) / Math.max(.01, s.a.distanceTo(s.b)), .1, 1), o = V(); for (let i = 0; i < n; i++) { o.lerpVectors(s.a, s.b, clamp(t + rand(-.16, .16), .05, 1)); this.add(SPARK, o, this.fan(go, .7, 2.5, 8), rand(.011, .022), rand(.14, .4), [9, 4.4 + Math.random() * 2.4, 1.4 + Math.random() * 1.4, 1], { g: 11, drag: 2.5 }); } this.add(GLINT, p, V(), .32, .12, [5, 4.2, 3, .9]); }
  parry(p, dir, full = true) { this.sparks(p, dir, full ? 28 : 18, full ? 1.25 : 1); if (!full) return; this.add(RING, p, V(), .5, .24, [.5, .75, 1.15, .7]); this.add(GLINT, p, V(), .5, .2, [2.0, 2.6, 3.6, 1]); }
  glint(p, heavy) { this.add(GLINT, p, V(), heavy ? .5 : .33, heavy ? .4 : .3, heavy ? [7, 1.5, .8, 1] : [3.4, 4.2, 5.4, .95]); }
  straw(p, dir, n = 14) { const y = this.G.world.height(p.x, p.z) + .02; for (let i = 0; i < n; i++) { const h = rand(.75, 1.1); this.add(BIT, p, this.fan(dir, .9, .8, 3.6).add(V(0, 1, 0)), rand(.035, .085), rand(.7, 1.5), [.80 * h, .60 * h, .30 * h, 1], { g: 5.5, drag: 2.6, floor: y }); } this.add(PUFF, p, dir.clone().multiplyScalar(.5), .32, .5, [.75, .65, .45, .28]); }
  chips(p, dir, n = 9) { const y = this.G.world.height(p.x, p.z) + .02; for (let i = 0; i < n; i++) { const h = rand(.6, 1.1); this.add(BIT, p, this.fan(dir, .8, 1.2, 4), rand(.02, .05), rand(.5, 1), [.42 * h, .29 * h, .19 * h, 1], { g: 9, drag: 1.6, floor: y }); } this.snow(p, 3); }
  snow(p, n = 6, size = .22) { for (let i = 0; i < n; i++) this.add(PUFF, V(rand(-.12, .12), rand(-.03, .08), rand(-.12, .12)).add(p), V(rand(-.8, .8), rand(.2, .9), rand(-.8, .8)), size * rand(.7, 1.3), rand(.45, .9), [.85, .92, 1, .4], { g: .8, drag: 2.5 }); }
  /** the cut itself: a brush stroke along the blade's path and a few drops */
  ink(p, dir, heavy) { const k = heavy ? 1.25 : 1, c = [.098, .007, .009, .95]; this.add(INK, p, dir, .25 * k, .24, c, { drag: 60 }); for (let i = 0; i < 22 * k; i++) this.add(DROP, p, this.fan(dir, .65, 1.2, 4.6), rand(.007, .017), rand(.25, .55), c, { g: 9.5, drag: 1.2 }); }

  update(dt) {
    const s = U.uSunCol.value, a = U.uSky.value; this.lit.value.setRGB(clamp(a.r * .75 + s.r * .35 + .015, 0, 1.3), clamp(a.g * .75 + s.g * .35 + .015, 0, 1.3), clamp(a.b * .75 + s.b * .35 + .02, 0, 1.3)); for (const r of this.ribbons) r.update(dt); const L = this.list;
    for (let i = L.length - 1; i >= 0; i--) { const p = L[i]; p.t += dt; if (p.t >= p.life) { L.splice(i, 1); continue; } p.v.y -= p.g * dt; const k = Math.exp(-p.drag * dt); if (p.kind !== INK) { p.v.multiplyScalar(k); p.p.addScaledVector(p.v, dt); } if (p.p.y < p.floor) { p.p.y = p.floor; p.v.set(0, 0, 0); } }
    L.forEach((p, i) => { p.p.toArray(this.aP.array, i * 3); p.v.toArray(this.aV.array, i * 3); this.aD.array.set([p.kind, p.size, p.t / p.life, p.seed], i * 4); this.aC.array.set(p.c, i * 4); }); this.g.instanceCount = L.length; this.mesh.visible = L.length > 0; if (L.length) for (const b of [this.aP, this.aV, this.aD, this.aC]) b.needsUpdate = true;
  }
}
