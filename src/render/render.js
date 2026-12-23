// The render system: owns the look. Creates G.sky and G.weather, then sky, lamps, water, snow, trails and the image pipeline.
import * as THREE from 'three';
import { U, texturesReady, setTextureLimits, setAlphaToCoverage } from './materials.js';
import { QUAL, Governor, guessTier } from '../core/quality.js';
import { SHADOW } from '../core/instances.js';
import { Sky } from './sky.js';
import { Weather, bakeShelter } from './weather.js';
import { Lights } from './lights.js';
import { Trails } from './trails.js';
import { Water } from './water.js';
import { backdrop } from './backdrop.js';
import { Post } from './post.js';
const { damp } = THREE.MathUtils, chest = new THREE.Vector3();

export async function create(G) {
  const r = G.renderer, W = G.world; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false; G.camera.layers.enable(2); setTextureLimits(G.quality.tex ?? 2048, Math.min(8, r.capabilities.getMaxAnisotropy()));
  const sky = G.sky = new Sky(G), post = new Post(r, G.scene, G.camera, sky.sun), weather = G.weather = new Weather(G, post.overlay); await texturesReady(); bakeShelter(G); U.uWater.value = W.water; for (const c of W.chunks) c.mesh.renderOrder = 10; U.uDim = { value: 0 };
  const lights = new Lights(G, post.overlay), trails = new Trails(G), water = new Water(G), far = backdrop(G), gov = new Governor(); let scale = 1, inside = 0, first = true, tier = G.quality.name;
  const setTier = name => { Object.assign(G.quality, QUAL[name]); tier = name; const s = sky.sun.shadow; if (s.mapSize.x !== G.quality.shadow) { s.mapSize.set(G.quality.shadow, G.quality.shadow); s.map?.dispose(); s.map = null; } post.steps = G.quality.steps; post.ao = G.quality.ao; setAlphaToCoverage(G.quality.msaa > 0); };
  const R = {
    sky, weather, lights, trails, water, post, backdrop: far, governor: gov, get scale() { return scale; }, set scale(v) { scale = v; this.resize(); },
    resize() { const s = r.getDrawingBufferSize(new THREE.Vector2()), w = Math.max(16, Math.round(s.x * scale)), h = Math.max(16, Math.round(s.y * scale)); if (post.w === w && post.h === h && post.ms === G.quality.msaa) return; post.setSize(w, h, G.quality.msaa); post.ms = G.quality.msaa; water.setSize(w, h, G.quality.mirror ?? 0); weather.u.uPx.value = 1 / h; },
    update(dt) {
      U.uTime.value += dt; const p = G.player?.pos ?? G.camera.position, room = G.player?.room ?? (G.player ? W.roomAt(chest.copy(p).setY(p.y + 1)) : null); if (G.freeCam) { G.camera.position.set(...G.freeCam.pos); }
      weather.update(dt, G.camera, !!room); sky.update(dt, weather.v); U.uDim.value = Math.max(sky.duskK * .75, weather.v.cloud * .30); U.uPlayer.value.copy(p); lights.update(dt); water.update(dt); trails.update(dt, p); const cr = W.roomAt(G.camera.position); inside = first ? (cr ? 1 : 0) : damp(inside, cr ? 1 : 0, 3.5, dt); first = false;
      const n = U.uNight.value; U.uRoomAmb.value.setRGB(.118, .082, .062).multiplyScalar(1 - .35 * n); const f = post.mFinal.uniforms; f.uExp.value = sky.exposure * (1 + inside * .10); f.uDusk.value = sky.duskK * (1 - weather.v.cloud * .4); f.uIn.value = inside; post.mMarch.uniforms.uShaft.value = (.30 + weather.v.haze * .85) * (1 - weather.v.sun * .75) * (sky.isDay ? 1 : .55) * (1 - inside * .4);
      const L = SHADOW; const c = G.freeCam ? chest.set(...G.freeCam.look).sub(G.camera.position).setY(0).normalize().multiplyScalar(38).add(G.camera.position) : p; sky.follow(c); L.on = true; L.dir.copy(sky.lightDir); L.center.copy(sky.center); L.half = sky.half;
    },
    render() {
      r.info.reset(); G.camera.updateMatrixWorld(); const fo = U.uFocus.value; if (G.player && G.state === 'play' && !G.freeCam) { const p = G.player.pos; fo.set(p.x, p.y + 1.15, p.z, 1); } else fo.w = 0; sky.paint(r); const need = r.shadowMap; need.autoUpdate = true; water.mirror(r, G.scene); post.render([weather.u, lights.hu]);
      if (!G.test && G.state === 'play') { const a = gov.update(G.dt, 1000 / Math.max(1, G.fps), G.quality, G.settings.quality === 'auto'); if (a === 'scale') { scale = gov.scale; R.resize(); } else if (a === 'down') { const o = ['high', 'medium', 'low'], n = o[o.indexOf(tier) + 1]; if (n) { setTier(n); scale = 1; G.resize(); } else gov.wait = 1e9; } }
    },
    /** quality chosen in the menu: 'auto' | 'low' | 'medium' | 'high' */
    setQuality(q) { const n = QUAL[q] ? q : guessTier(r); if (n === tier) return; setTier(n); scale = 1; gov.reset(); G.resize(); },
  };
  let asked = G.settings.quality; G.events.on('settings', s => { if (s.quality !== asked) { asked = s.quality; R.setQuality(s.quality); } }); G.events.on('state', ({ from, to }) => { if (to === 'title' || (from === 'title' && to === 'play' && !R.started)) R.started = to === 'play'; });
  setTier(tier); R.resize(); return R;
}
