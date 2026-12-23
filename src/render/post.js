// Hand-written pipeline: MSAA scene (fog is already in the materials) -> half-res light shafts + AO -> composite -> flakes and halos -> bloom -> grade, tonemap, dither.
import * as THREE from 'three';
import { U } from './materials.js';
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const RECON = /* glsl */`uniform sampler2D tDepth; uniform mat4 uInvVP; uniform vec3 uCam; uniform vec2 uNF;
float linZ(float d){ float z = d*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); } vec3 worldAt(vec2 uv, float d){ vec4 p = uInvVP*vec4(uv*2.-1., d*2.-1., 1.); return p.xyz/p.w; } float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056,.00583715)))); }
`;
const HALF = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false };
export class Post {
  constructor(renderer, scene, camera, sun) {
    Object.assign(this, { renderer, scene, camera, sun }); this.overlay = new THREE.Scene(); this.steps = 24; this.ao = 1; this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.cam2 = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const sh = this.shared = { tDepth: { value: null }, uInvVP: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() }, uNF: { value: new THREE.Vector2() }, uSunDir: U.uSunDir, uTime: U.uTime, uSunCol: U.uSunCol }, v = x => ({ value: x }), V2 = () => v(new THREE.Vector2());
    const mk = (fragmentShader, uniforms = {}, defines = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms: { ...sh, ...uniforms }, defines, depthTest: false, depthWrite: false });
    this.mMarch = mk(/* glsl */`varying vec2 vUv; ${RECON} uniform highp sampler2DShadow tShadow; uniform mat4 uShadowM; uniform vec3 uSunDir; uniform vec2 uRes; uniform float uProj, uShaft;
      float sh(vec3 p){ vec4 c = uShadowM*vec4(p,1.); if(any(lessThan(c.xy,vec2(0.)))||any(greaterThan(c.xy,vec2(1.)))||c.z>1.) return .6; return texture(tShadow, vec3(c.xy, c.z-.0008)); }
      void main(){ float d = texture2D(tDepth, vUv).r; vec3 P = worldAt(vUv, d), V = P-uCam; float L = length(V); V /= L; float z = linZ(d), n = ign(gl_FragCoord.xy), s = 0.;
        #if STEPS > 0
        if (uShaft > .001) { float T = min(L, 80.); for(int i=0;i<STEPS;i++){ float t = (float(i)+n)/float(STEPS); t *= t; vec3 p = uCam+V*t*T; s += sh(p)*2.*sqrt(t)/float(STEPS)*exp(-max(p.y-uCam.y,0.)*.04)*exp(-t*T*.010); } s *= T/80.; }
        #endif
        float ao = 0.;
        #if AO
        if (L < 70.) { vec3 N = normalize(cross(dFdx(P), dFdy(P))); if (dot(N,V)>0.) N=-N; float R = .85, sr = clamp(R*uProj/z, .004, .13), a = n*6.283;
          for(int i=0;i<12;i++){ float r = (float(i)+.5)/12.; a += 2.39996; vec2 u = vUv+vec2(cos(a),sin(a)*uRes.x/uRes.y)*sr*sqrt(r); vec3 q = worldAt(u, texture2D(tDepth,u).r)-P; float l = length(q); ao += max(0., dot(q/l,N)-.14)*smoothstep(R*2., R*.3, l); } ao = min(ao*.17, 1.)*smoothstep(70.,35.,L); }
        #endif
        gl_FragColor = vec4(s, 1.-ao, z, 1.); }`, { tShadow: v(null), uShadowM: v(null), uRes: V2(), uProj: v(1), uShaft: v(1) }, { STEPS: 24, AO: 1 });
    this.mBlur = mk(/* glsl */`varying vec2 vUv; uniform sampler2D tA; uniform vec2 uDir; void main(){ vec3 c = texture2D(tA,vUv).rgb; vec2 s = c.rg; float w = 1.; for(int i=-4;i<=4;i++){ if(i==0) continue; vec3 q = texture2D(tA, vUv+uDir*float(i)).rgb; float k = exp(-float(i*i)*.07)/(1.+abs(q.b-c.b)*5./(.15+c.b*.10)); s += q.rg*k; w += k; } gl_FragColor = vec4(s/w, c.b, 1.); }`, { tA: v(null), uDir: V2() });
    this.mComp = mk(/* glsl */`varying vec2 vUv; ${RECON} uniform sampler2D tScene, tV; uniform vec2 uHalf; uniform vec3 uSunDir, uSunCol; uniform float uShaft;
      void main(){ vec3 col = texture2D(tScene, vUv).rgb; float d = texture2D(tDepth, vUv).r; vec3 V = normalize(worldAt(vUv,d)-uCam); float z = linZ(d); vec2 acc = vec2(0.); float w = 1e-4; for(int i=0;i<4;i++){ vec2 o = vec2(float(i&1)-.5, float(i>>1)-.5)*uHalf; vec3 q = texture2D(tV, vUv+o).rgb; float k = 1./(.02+abs(q.b-z)/z); acc += q.rg*k; w += k; } acc /= w;
        if (d < .99999) { float glow = smoothstep(.9,2.2,max(col.r,col.g)); col *= mix(mix(vec3(.13,.18,.30), vec3(1.), acc.g), vec3(1.), glow); } float mu = max(dot(V,uSunDir),0.); col += uSunCol*acc.r*(.05+.30*pow(mu,4.)+.55*pow(mu,20.))*uShaft; gl_FragColor = vec4(col, 1.); }`, { tScene: v(null), tV: v(null), uHalf: V2(), uShaft: this.mMarch.uniforms.uShaft });
    this.mDown = mk(/* glsl */`varying vec2 vUv; uniform sampler2D tA; uniform vec2 uPx; uniform float uFirst; void main(){ vec3 c = texture2D(tA,vUv).rgb*4.; c += texture2D(tA,vUv+uPx).rgb+texture2D(tA,vUv-uPx).rgb+texture2D(tA,vUv+vec2(uPx.x,-uPx.y)).rgb+texture2D(tA,vUv+vec2(-uPx.x,uPx.y)).rgb; c/=8.; if(uFirst>.5){ c = min(max(c,vec3(0.)), vec3(10.)); float l = max(c.r,max(c.g,c.b)); c *= smoothstep(.85,2.1,l); } gl_FragColor = vec4(c,1.); }`, { tA: v(null), uPx: V2(), uFirst: v(0) });
    this.mUp = mk(/* glsl */`varying vec2 vUv; uniform sampler2D tA; uniform vec2 uPx; void main(){ vec3 c = vec3(0.); for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++) c += texture2D(tA, vUv+vec2(x,y)*uPx).rgb*(x==0?2.:1.)*(y==0?2.:1.); gl_FragColor = vec4(c/16.*.88,1.); }`, { tA: v(null), uPx: V2() }); this.mUp.blending = THREE.AdditiveBlending; this.mUp.transparent = true;
    this.mFinal = mk(/* glsl */`varying vec2 vUv; uniform sampler2D tA, tBloom; uniform vec2 uPx; uniform float uTime, uExp, uNight, uDusk, uIn, uFade; float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056,.00583715)))); }
      vec3 tone(vec3 x){ return clamp((x*(2.35*x+.05))/(x*(2.25*x+.62)+.13),0.,1.); }
      void main(){
        #if FXAA
        vec3 rM = texture2D(tA,vUv).rgb, c; { vec3 w = vec3(.3,.59,.11); float m = dot(rM,w), nw = dot(texture2D(tA,vUv+vec2(-1.,-1.)*uPx).rgb,w), ne = dot(texture2D(tA,vUv+vec2(1.,-1.)*uPx).rgb,w), sw = dot(texture2D(tA,vUv+vec2(-1.,1.)*uPx).rgb,w), se = dot(texture2D(tA,vUv+uPx).rgb,w); vec2 d = vec2(-((nw+ne)-(sw+se)), (nw+sw)-(ne+se)); float r = max((nw+ne+sw+se)*.03,.008), k = 1./(min(abs(d.x),abs(d.y))+r); d = clamp(d*k,-6.,6.)*uPx; vec3 a = .5*(texture2D(tA,vUv+d*(1./3.-.5)).rgb+texture2D(tA,vUv+d*(2./3.-.5)).rgb), b = a*.5+.25*(texture2D(tA,vUv-d*.5).rgb+texture2D(tA,vUv+d*.5).rgb); float lb = dot(b,w), lo = min(m,min(min(nw,ne),min(sw,se))), hi = max(m,max(max(nw,ne),max(sw,se))); c = (lb < lo || lb > hi) ? a : b; }
        #else
        vec3 c = texture2D(tA,vUv).rgb;
        #endif
        c += texture2D(tBloom,vUv).rgb*(.085+.05*uNight); vec2 q = vUv-.5; c *= (1.-dot(q,q)*mix(.42,.62,uNight))*uExp; c = tone(c*1.06); float l = dot(c, vec3(.3,.59,.11));
        // grade: cold blue shadows, clean whites, warm lights left alone; violet lift at dusk, deep blue floor at night, honey indoors
        float warm = smoothstep(.0,.25,c.r-c.b), sh = (1.-smoothstep(0.,.55,l))*(1.-warm); c = mix(c, c*vec3(.86,.99,1.16), sh*.75*(1.-uIn*.8)*(1.-.65*uNight)); c.g *= 1.-.075*warm*smoothstep(.25,.0,c.r-c.g-.12)*uIn-.02*warm; c = mix(c, c*vec3(1.035,.975,1.03), uDusk*.8*(1.-uIn)); c = mix(vec3(dot(c,vec3(.3,.59,.11))), c, 1.08);
        c = pow(max(c,0.), vec3(1./2.2)); c += vec3(.006,.012,.030)*uNight*(1.-l)*(1.-uIn*.7); c = mix(c, c*c*(3.-2.*c), .30); float n = ign(gl_FragCoord.xy)+ign(gl_FragCoord.xy+31.7)-1.; gl_FragColor = vec4((c+n/255.)*(1.-uFade),1.); }`, { tA: v(null), tBloom: v(null), uPx: V2(), uExp: v(1), uNight: U.uNight, uDusk: v(0), uIn: v(0), uFade: v(0) }, { FXAA: 0 });
  }
  setSize(w, h, samples) {
    [this.rtS, this.rtA, this.rtB, this.rtC, ...(this.mips ?? [])].forEach(r => { r?.depthTexture?.dispose(); r?.dispose(); }); this.rtS = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType) }); const hw = Math.ceil(w / 2), hh = Math.ceil(h / 2);
    this.rtA = new THREE.WebGLRenderTarget(hw, hh, { ...HALF, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.rtB = this.rtA.clone(); this.rtC = new THREE.WebGLRenderTarget(w, h, HALF); this.mips = []; for (let i = 0, a = hw, b = hh; i < 6 && b > 6; i++, a >>= 1, b >>= 1) this.mips.push(new THREE.WebGLRenderTarget(a, b, HALF)); this.w = w; this.h = h; this.mMarch.uniforms.uRes.value.set(hw, hh); this.mComp.uniforms.uHalf.value.set(1 / hw, 1 / hh); this.mFinal.uniforms.uPx.value.set(1 / w, 1 / h); const fx = samples ? 0 : 1; if (this.mFinal.defines.FXAA !== fx) { this.mFinal.defines.FXAA = fx; this.mFinal.needsUpdate = true; }
  }
  pass(m, target, clear = false) { this.quad.material = m; this.renderer.autoClear = clear; this.renderer.setRenderTarget(target); this.renderer.render(this.quad, this.cam2); }
  /** depthUsers: uniform blocks that need { tDepth, uNF, uRes } for the overlay */
  render(depthUsers = []) {
    const { renderer: r, camera: c } = this, S = this.shared; r.autoClear = true; r.setRenderTarget(this.rtS); r.render(this.scene, c); S.tDepth.value = this.rtS.depthTexture; S.uCam.value.setFromMatrixPosition(c.matrixWorld); S.uNF.value.set(c.near, c.far); S.uInvVP.value.multiplyMatrices(c.matrixWorld, c.projectionMatrixInverse);
    const m = this.mMarch; if (m.defines.STEPS !== this.steps || m.defines.AO !== this.ao) { m.defines.STEPS = this.steps; m.defines.AO = this.ao; m.needsUpdate = true; } m.uniforms.tShadow.value = this.sun.shadow.map?.depthTexture ?? null; m.uniforms.uShadowM.value = this.sun.shadow.matrix; m.uniforms.uProj.value = c.projectionMatrix.elements[0] * .5; if (m.uniforms.tShadow.value) this.pass(m, this.rtA);
    const b = this.mBlur.uniforms; b.tA.value = this.rtA.texture; b.uDir.value.set(2 / this.w, 0); this.pass(this.mBlur, this.rtB); b.tA.value = this.rtB.texture; b.uDir.value.set(0, 2 / this.h); this.pass(this.mBlur, this.rtA); this.mComp.uniforms.tScene.value = this.rtS.texture; this.mComp.uniforms.tV.value = this.rtA.texture; this.pass(this.mComp, this.rtC);
    for (const u of depthUsers) { u.tDepth.value = S.tDepth.value; u.uNF.value.set(c.near, c.far); u.uRes.value.set(this.w, this.h); } r.autoClear = false; r.setRenderTarget(this.rtC); r.render(this.overlay, c);
    const d = this.mDown.uniforms; let src = this.rtC; this.mips.forEach((t, i) => { d.tA.value = src.texture; d.uPx.value.set(1 / src.width, 1 / src.height); d.uFirst.value = i ? 0 : 1; this.pass(this.mDown, t); src = t; }); for (let i = this.mips.length - 1; i > 0; i--) { const s = this.mips[i]; this.mUp.uniforms.tA.value = s.texture; this.mUp.uniforms.uPx.value.set(1 / s.width, 1 / s.height); this.pass(this.mUp, this.mips[i - 1]); }
    this.mFinal.uniforms.tA.value = this.rtC.texture; this.mFinal.uniforms.tBloom.value = this.mips[0].texture; this.pass(this.mFinal, null); r.autoClear = true;
  }
}
