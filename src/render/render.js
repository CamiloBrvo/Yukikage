// The render system: owns the look. Creates G.sky and G.weather, then sky, lamps, water, snow, trails and the image pipeline.
import * as THREE from 'three';
import { U, texturesReady, setTextureLimits, setAlphaToCoverage } from './materials.js';
import { QUAL, Governor, guessTier } from '../core/quality.js';
import { SHADOW, CLOSED } from '../core/instances.js';
import { Sky } from './sky.js';
import { Weather } from './weather.js';
import { MapWindow } from './window.js';
import { buildRivers } from './river.js';
import { Lights } from './lights.js';
import { Trails } from './trails.js';
import { Water } from './water.js';
import { backdrop } from './backdrop.js';
import { Post } from './post.js';
import { Look } from './look.js';
import * as mats from './materials.js';
import { Rain } from './rain.js';
import { Leaves } from './leaves.js';
const { damp, clamp, smoothstep } = THREE.MathUtils, chest = new THREE.Vector3(), fwd = new THREE.Vector3(), eye = new THREE.Vector3(), M4 = new THREE.Matrix4(), VR = new THREE.Vector3(), VU = new THREE.Vector3(), VD = new THREE.Vector3(), SUNLIKE = new THREE.Color();

/** What the lens keeps sharp. far: start of the blur behind, farR: how fast it grows, blur: its size in pixels (image 1215 px high) ; near, nearR, blurN: the same in front.
 *  Exploring it is barely there; it deepens when standing still, sitting, talking, aiming at an enemy and on the title. Setting: G.settings.dof = false switches it off. */
class Focus {
  constructor(G, lens) { this.G = G; this.l = lens; this.still = this.talk = this.t = 0; this.seen = 40; this.first = true; G.events.on('talk', e => { this.talk = clamp(2.4 + (e?.text?.length ?? 20) * .055, 3, 9); this.npc = e?.npc?.pos ?? null; }); G.events.on('state', () => { this.first = true; }); }
  update(dt, inside) {
    const { G, l } = this, P = G.player, c = G.camera, play = G.state === 'play' && P && !G.freeCam; let g;
    if (G.state === 'title') g = [70, 90, 3.2, 9, 6, 6]; else if (!play) g = P && !G.freeCam ? null : [34, 90, 1.7, .5, .8, 4]; else {
      const d = c.position.distanceTo(eye.copy(P.pos).setY(P.pos.y + 1.2)); this.still = P.speed > .4 || P.climbing || G.input.mx || G.input.my ? Math.max(0, this.still - dt * 3) : this.still + dt; this.talk -= dt; const T = P.lockTarget, tp = T?.pos ?? (T?.isVector3 ? T : null);
      if ((this.t -= dt) < 0) { this.t = .12; c.getWorldDirection(fwd); eye.addScaledVector(fwd, .8); const h = G.world.col.raycast(eye, fwd, 70, { terrain: true }); this.seen = d + .8 + (h ? h.distance : 70); }   // what stands in the middle of the view stays sharp
      const nr = Math.max(.35, d - .72), nn = Math.max(.25, nr * .55); g = inside > .5 ? [Math.max(d + 3.5, 6), 9, 1.5, nr, nn, 5] : [Math.max(26, this.seen + 4), 75, 1.7, nr, nn, 5];
      const mix = (k, to) => { if (k > 0) g = g.map((v, i) => v + (to[i] - v) * k); }; const near = clamp(this.seen, d + 1.5, 45);
      mix(smoothstep(this.still, 1.6, 4), [Math.max(d + 2.5, near + 3), 26, inside > .5 ? 2.4 : 2.8, nr, nn, 7]); if (P.state === 'sit' || P.seat) mix(1, [d + 3, 12, inside > .5 ? 4 : 5.5, nr, nn, 7]);
      if (this.talk > 0) { const e = this.npc ? c.position.distanceTo(this.npc) : d + 1.5; if (e < 9) mix(1, [Math.max(d, e) + 1, 7, inside > .5 ? 4.5 : 6.5, nr, nn, 7]); }
      if (tp) { const e = c.position.distanceTo(tp); mix(1, [Math.max(d, e) + 2.5, 12, 5.5, nr, nn, 7]); } }
    if (!g) return; const k = this.first ? 1 : 1 - Math.exp(-(g[0] < l.far ? 2.2 : 5) * dt); this.first = false; ['far', 'farR', 'blur', 'near', 'nearR', 'blurN'].forEach((n, i) => { l[n] += (g[i] - l[n]) * k; });
  }
}

export async function create(G) {
  const r = G.renderer, W = G.world; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false; G.camera.layers.enable(2); setTextureLimits(G.quality.tex ?? 2048, Math.min(8, r.capabilities.getMaxAnisotropy()));
  const sky = G.sky = new Sky(G), post = new Post(r, G.scene, G.camera, sky.sun), weather = G.weather = new Weather(G, post.overlay); await texturesReady(); const maps = new MapWindow(G); maps.now(0, 48); U.uWater.value = W.water; for (const c of W.chunks) c.mesh.renderOrder = 10; U.uDim = { value: 0 };
  const rain = new Rain(G, post.overlay, mats), leaves = new Leaves(G, mats);
  const lights = new Lights(G, post.overlay), trails = new Trails(G), water = new Water(G), river = buildRivers(G), far = backdrop(G), gov = new Governor(), focus = new Focus(G, post.lens), look = post.look = new Look(G, post); let adapt = 0, keyK = 0, keyL = null; const comp = post.mComp.uniforms, march = post.mMarch.uniforms; let scale = 1, glass = .4, inside = 0, first = true, tier = G.quality.name;
  const setTier = name => { Object.assign(G.quality, QUAL[name]); tier = name; const s = sky.sun.shadow; if (s.mapSize.x !== G.quality.shadow) { s.mapSize.set(G.quality.shadow, G.quality.shadow); s.map?.dispose(); s.map = null; } post.steps = G.quality.steps; post.ao = G.quality.ao; R.lensOk = !!G.quality.lens; setAlphaToCoverage(G.quality.msaa > 0); };
  const R = {
    rain, leaves, sky, weather, lights, trails, water, post, focus, look, backdrop: far, governor: gov, maps, get scale() { return scale; }, set scale(v) { scale = v; this.resize(); },
    /** functions called after the last pass, with the finished image on screen and post.shared.tDepth still valid (the day sign of ui/minimap.js) */
    after: [],
    resize() { const s = r.getDrawingBufferSize(new THREE.Vector2()), w = Math.max(16, Math.round(s.x * scale)), h = Math.max(16, Math.round(s.y * scale)); if (post.w === w && post.h === h && post.ms === G.quality.msaa) return; post.setSize(w, h, G.quality.msaa); post.ms = G.quality.msaa; water.setSize(w, h, G.quality.mirror ?? 0); weather.u.uPx.value = 1 / h; },
    update(dt) {
      U.uTime.value += dt; const p = G.player?.pos ?? G.camera.position, room = G.player?.room ?? (G.player ? W.roomAt(chest.copy(p).setY(p.y + 1)) : null); if (G.freeCam) { G.camera.position.set(...G.freeCam.pos); }
      weather.update(dt, G.camera, !!room); rain.update(dt, G.camera); leaves.update(dt, G.camera); sky.update(dt, weather.v); U.uDim.value = Math.max(sky.duskK * .75, weather.v.cloud * .30); U.uPlayer.value.copy(p); maps.update(G.freeCam ? G.camera.position : p); lights.update(dt); water.update(dt); trails.update(dt, p); const cr = W.roomAt(G.camera.position); inside = first ? (cr ? 1 : 0) : damp(inside, cr ? 1 : 0, 3.5, dt); adapt = first ? inside : damp(adapt, inside, inside > adapt ? .9 : 1.5, dt); first = false;
      const n = U.uNight.value; { const d = lights.day, g = cr ? cr.glass : room?.glass ?? .4; glass = damp(glass, g, 3, dt); const e = d * (.45 + .55 * glass), q = 1 - d; U.uRoomAmb.value.setRGB((.088 + .050 * (1 - n)) * q + d * .098, (.066 + .046 * (1 - n)) * q + d * .100, (.058 + .046 * (1 - n)) * q + d * .108).multiplyScalar(1 - .26 * n); U.uRoomAmb.value.r += e * .115; U.uRoomAmb.value.g += e * .150; U.uRoomAmb.value.b += e * .188; }      // by day the cool light of the papers fills the room, the more paper the brighter
      const f = post.mFinal.uniforms; f.uExp.value = sky.exposure * (1 + inside * .14) * (1 + clamp(adapt - inside, -.6, .8) * (sky.isDay ? .55 * (1 - weather.v.sun * .5) : .12)); f.uDusk.value = sky.duskK * (1 - weather.v.cloud * .4); f.uIn.value = inside * (1 - .6 * lights.day); post.mMarch.uniforms.uShaft.value = (.36 + weather.v.haze * .85) * (1 - weather.v.sun * .75) * (sky.isDay ? 1 : .55) * (1 - inside * .4);
      this.keyLight(dt, p, room, cr, n); focus.update(dt, inside); look.update(dt, inside); post.lensOn = this.lensOk && G.settings.dof !== false;
      const out = !CLOSED.on || CLOSED.open; if (far.visible !== out) { far.visible = out; water.show(out); river.visible = out; }                 // behind closed doors nothing of the valley is drawn
      const L = SHADOW; const c = G.freeCam ? chest.set(...G.freeCam.look).sub(G.camera.position).setY(0).normalize().multiplyScalar(38).add(G.camera.position) : chest.set(0, 0, -1).transformDirection(G.camera.matrixWorld).setY(0).normalize().multiplyScalar(room ? 0 : 20).add(p); sky.follow(c); L.on = true; L.dir.copy(sky.lightDir); L.center.copy(sky.center); L.half = sky.half;
    },
    /** contact shadows, rim light of the hero, and the windows that shine into the room of the lens */
    keyLight(dt, p, room, cr, n) {
      let best = null, bk = 0; for (const l of W.lamps) { if (!l.on || (l.room ?? null) !== (room ?? null)) continue; const d2 = (l.pos.x - p.x) ** 2 + (l.pos.z - p.z) ** 2 + (l.pos.y - p.y - 1) ** 2; if (d2 > 60) continue; const k = l.power / (d2 + 1.2) * (l === keyL ? 1.25 : 1); if (k > bk) { bk = k; best = l; } }
      const sun = sky.sun.intensity, lampy = room ? 1 : bk * U.uLampK.value.x > sun * 1.3 && n > .4, want = room && !best ? null : lampy ? best : 'sun'; if (want !== keyL) { keyK -= dt * 5; if (keyK <= 0) { keyK = 0; keyL = want; } } else keyK = Math.min(1, keyK + dt * 4);
      const K = march.uKey.value; if (keyL && keyL !== 'sun') K.set(keyL.pos.x, keyL.pos.y, keyL.pos.z, room ? 1 : .8); else K.set(sky.lightDir.x, sky.lightDir.y, sky.lightDir.z, 0); march.uKeyK.value = keyL ? keyK * (keyL === 'sun' ? 1 : .9) : 0; march.uAoR.value = .85 + inside * .55; comp.uAoTint.value.setRGB(.13 + .07 * inside, .18 - .06 * inside, .30 - .20 * inside);
      const s = U.uSky.value, c = U.uSunCol.value; if (keyL === 'sun') comp.uConTint.value.setRGB(...['r', 'g', 'b'].map(k => clamp((s[k] + .08) / (s[k] + .08 + c[k] * .26), .2, .9))); else if (room) comp.uConTint.value.setRGB(.42, .33, .31); else comp.uConTint.value.setRGB(.42, .44, .56);
      // rim: the colour of the sky and of the low sun, strongest at dusk and at night
      const P = G.player, on = P && G.state === 'play' && !G.freeCam; if (P) comp.uHero.value.set(p.x, p.y + .95, p.z, 1); comp.uFill.value = P && G.state === 'play' ? (room ? .12 : .60 * n + .15 * sky.duskK) : 0; comp.uRim.value = on ? (room ? .30 : .30 + .55 * Math.max(n, sky.duskK)) * (weather.v.sun > .5 ? .8 : 1) : 0; const rc = comp.uRimCol.value; if (room) rc.setRGB(1.5, .95, .55); else { rc.copy(s).multiplyScalar(1.6 + 3.2 * n).lerp(SUNLIKE.copy(c).multiplyScalar(.9), .45); } VD.copy(sky.lightDir).transformDirection(G.camera.matrixWorldInverse); comp.uRimDir.value.copy(VD);
      let k = 0; const S = post.shared; if (cr && sky.lightDir.y > 0) { const D = sky.lightDir, list = lights.windows.filter(w => w.room === cr && w.n.dot(D) > .12).slice(0, 4); for (const w of list) { const len = Math.min(6, (w.pos.y + w.hh - (cr.center.y - cr.half.y)) / Math.max(.2, D.y) * 1.05); VR.set(w.n.z, 0, -w.n.x); S.uWin.value[k++].makeBasis(VR.clone().multiplyScalar(w.hw), VU.set(0, w.hh, 0), chest.copy(D).multiplyScalar(-len)).setPosition(w.pos).invert(); } }
      S.uWinN.value = k; comp.uPanN.value = cr ? lights.frames(cr, comp.uPan.value, 8, comp.uPanR.value) : 0; comp.uPanK.value.set(lights.day * (1 - n), n, inside); const day = (sky.isDay ? 1 : .30) * (1 - weather.v.sun * .7); S.uWinCol.value.copy(c).multiplyScalar(.38 * day).lerp(SUNLIKE.setRGB(1.0, .72, .42).multiplyScalar(day), .30);
    },
    render() {
      r.info.reset(); G.camera.updateMatrixWorld(); const fo = U.uFocus.value; if (G.player && G.state === 'play' && !G.freeCam) { const p = G.player.pos; fo.set(p.x, p.y + 1.15, p.z, 1); } else fo.w = 0; sky.paint(r); const need = r.shadowMap; need.autoUpdate = true; if (!CLOSED.on) water.mirror(r, G.scene); post.render([weather.u, lights.hu, rain.u]); for (const f of this.after) f();
      if (!G.test && G.state === 'play') { const a = gov.update(G.dt, 1000 / Math.max(1, G.fps), G.quality, G.settings.quality === 'auto'); if (a === 'scale') { scale = gov.scale; R.resize(); } else if (a === 'down') { const o = ['high', 'medium', 'low'], n = o[o.indexOf(tier) + 1]; if (n) { setTier(n); scale = 1; G.resize(); } else gov.wait = 1e9; } }
    },
    /** quality chosen in the menu: 'auto' | 'low' | 'medium' | 'high' */
    setQuality(q) { const n = QUAL[q] ? q : guessTier(r); if (n === tier) return; setTier(n); scale = 1; gov.reset(); G.resize(); },
  };
  let asked = G.settings.quality; G.events.on('settings', s => { if (s.quality !== asked) { asked = s.quality; R.setQuality(s.quality); } }); G.events.on('state', ({ from, to }) => { if (to === 'title' || (from === 'title' && to === 'play' && !R.started)) R.started = to === 'play'; });
  // the paper of windows and doors marks itself in the alpha of the scene image (nothing else uses it): post.js cools it by day and darkens it at night without touching the bars
  G.scene.traverse(o => { for (const m of [o.material].flat()) if (m?.name === 'shoji') { m.blending = THREE.NoBlending; m.opacity = .5; m.needsUpdate = true; } });
  setTier(tier); R.resize(); return R;
}
