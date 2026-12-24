// What src/render/materials.js must know about rocks.glb, as exact text replacements (the lab tries them on a copy; the owner of materials.js applies them with:  node tools/rocks-material.mjs apply)
//  rock_granite, rock_slate, rock_basalt: colour and normal come from the atlas in the GLB (second UV set, green = towards +v, NOT flipped); the first UV set carries the fine grain public/textures/<name>_{col,nrm,orm}.webp (neutral colour, x2)
//  water_fall: living water, u 0..1 across, v runs down in metres
import fs from 'node:fs';
export const EDITS = [
  ["  if (own) {", `  if (/^rock_(granite|slate|basalt)$/.test(name) && src.map) { for (const t of [src.map, src.normalMap]) if (t) t.anisotropy = aniso; m = L({ map: src.map, normalMap: src.normalMap, color: 0xffffff }, { rock: 1, rough: .8, foot: [.45, .55, 0, 0] }); waiting.push(shared(name).then(t => { if (t.map) { m.userData.tile = t; m.needsUpdate = true; } })); return m; }
  if (name === 'water_fall') return L({ color: src.color?.clone() ?? 0xbcd4e0, transparent: true, depthWrite: false, side: THREE.DoubleSide }, { fall: 1, rough: .15, dust: 0 });
  if (own) {`],
  ["return L({ color }, { ice: true, rough: .12, dust: .25 });", "return src.userData?.big ? L({ color }, { ice: 2, rough: .42, dust: .35 }) : L({ color }, { ice: true, rough: .12, dust: .25 });"],
  [": ice ? /* glsl */`", `: ice === 2 ? /* glsl */\`{ vec3 V = normalize(cameraPosition-vWPos); float t1 = vWPos.x*2.1+vWPos.z*1.7, fl = vnoise(vec2(t1*1.9, vWPos.y*.22)), fn = vnoise(vec2(t1*6., vWPos.y*.8)), cl = vnoise(vec2(t1*.6+9., vWPos.y*.13)); vec3 n0 = normalize(wN), n = normalize(n0+vec3(fl-.5+(fn-.5)*.8,(fn-.5)*.35,.5-fn)*.42); float nv = saturate(dot(n,V)), fr = pow(1.-nv,4.), lum = dot(diffuseColor.rgb,vec3(.333)), frost = smoothstep(.36,.80, fl*.30+cl*.40+n0.y*.35+(lum-.40)*.6+(fn-.5)*.12); vec3 r2 = refract(-V,n,.77), h = normalize(uSunDir+V), env = texture2D(tSky, skyUV(vec3(r2.x,abs(r2.y)*.7+.25,r2.z)), 3.).rgb*gVis;
        env = mix(env, vec3(dot(env,vec3(.3,.5,.2))), .62); vec3 body = mix(outgoingLight*vec3(.60,.75,.82), env*diffuseColor.rgb*vec3(.66,.84,.92), .42); outgoingLight = mix(body, outgoingLight*1.05, frost)+uSky*fr*.40*gVis+uSunCol*pow(saturate(dot(n,h)),60.)*.5*(1.-frost*.6)*saturate(dot(reflectedLight.directDiffuse,vec3(2.))); }\` : ice ? /* glsl */\``],
  ["Object.assign(s.uniforms, U,", "const tile = mat.userData.tile; Object.assign(s.uniforms, U, tile ? { tTC: { value: tile.map }, tTN: { value: tile.normalMap }, tTO: { value: tile.orm } } : {},"],
  ["\\nvarying vec3 vWPos, vWN; varying float vFade, vRnd;", "\\n${o.rock || o.fall ? 'varying vec2 vTile;' : ''}varying vec3 vWPos, vWN; varying float vFade, vRnd;"],
  ["vFade = 1.; vRnd = .5;", "${o.rock || o.fall ? 'vTile = uv;' : ''} vFade = 1.; vRnd = .5;"],
  ["${hasOrm ? 'uniform sampler2D tOrm;' : ''}", "${hasOrm ? 'uniform sampler2D tOrm;' : ''}${o.rock || o.fall ? 'varying vec2 vTile;' : ''}${tile ? 'uniform sampler2D tTC, tTN, tTO;' : ''}"],
  ["    swap('#include <normal_fragment_maps>'", `    if (tile) f = f.replace('#include <color_fragment>', '#include <color_fragment>\\nfloat gLum = dot(diffuseColor.rgb, vec3(.3,.6,.1)); { float td = length(vWPos-cameraPosition); vec3 a = texture2D(tTC,vTile).rgb*2., b = texture2D(tTC,vTile*.231+.37).rgb*2.; diffuseColor.rgb *= mix(a*mix(vec3(1.),b,.35), vec3(1.), smoothstep(12.,46.,td)*.85); }');
    if (o.fall) f = f.replace('#include <color_fragment>', '#include <color_fragment>\\n{ vec2 w = vec2(vTile.x*3.2, vTile.y*.42-uTime*2.6); float a = vnoise(w)*.55+vnoise(w*vec2(2.7,1.9)+3.)*.3+vnoise(w*vec2(6.,3.7))*.15; diffuseColor.a = smoothstep(.34,.80,a)*.62*smoothstep(0.,.22,vTile.x)*smoothstep(1.,.78,vTile.x)*smoothstep(0.,2.,vTile.y)*(1.-smoothstep(23.,25.5,vTile.y)); diffuseColor.rgb *= .75+.6*a; }');
    swap('#include <normal_fragment_maps>'`],
  ["      ${terrain ? TERRAIN : ''}", `      \${tile ? 'gRough = clamp(texture2D(tTO,vTile).g*mix(.62,1.05,smoothstep(.012,.10,gLum)),.2,1.); { vec3 q = texture2D(tTN,vTile).xyz*2.-1.; q.y = -q.y; normal = normalize(getTangentFrame(-vViewPosition, normal, vTile)*vec3(q.xy*.95,q.z)); wN = (vec4(normal,0.)*viewMatrix).xyz; }' : ''}
      \${terrain ? TERRAIN : ''}`],
  ["!!mat.userData.orm; return mat;", "!!mat.userData.orm + !!mat.userData.tile + !!o.rock + !!o.fall; return mat;"],
];
export function patch(src) { for (const [a, b] of EDITS) { if (!src.includes(a)) throw new Error('materials.js has changed, not found: ' + a.slice(0, 80)); src = src.replace(a, () => b); } return src; }
if (process.argv[2] === 'apply') { const f = 'src/render/materials.js', s = fs.readFileSync(f, 'utf8'); if (s.includes('rock: 1')) console.log('already there'); else { fs.writeFileSync(f, patch(s)); console.log('patched', f); } }
