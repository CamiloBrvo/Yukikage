// Keyboard (physical keys, so ZQSD and WASD both work), mouse with pointer lock, and gamepad, exposed as named actions.
const KEYS = {
  KeyW: 'forward', ArrowUp: 'forward', KeyS: 'back', ArrowDown: 'back', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right',
  Space: 'jump', ShiftLeft: 'sprint', ShiftRight: 'sprint', ControlLeft: 'dodge', KeyC: 'dodge', KeyE: 'interact', KeyR: 'draw', KeyF: 'heavy', KeyH: 'hat',
  Tab: 'lock', Escape: 'pause', KeyP: 'pause', KeyN: 'weather', KeyT: 'time',
};
const MOUSE = { 0: 'attack', 2: 'block', 1: 'lock' };
const PAD = { 0: 'jump', 1: 'dodge', 2: 'attack', 3: 'heavy', 4: 'draw', 5: 'sprint', 6: 'block', 7: 'attack', 8: 'hat', 9: 'pause', 11: 'lock', 12: 'interact', 14: 'interact' };

export class Input {
  constructor(canvas) {
    this.canvas = canvas; this.down = new Set(); this.pressed = new Set(); this.released = new Set(); this.pad = new Set();
    this.mx = this.my = this.wheel = 0; this.enabled = true; this.move = { x: 0, y: 0 }; this.usingPad = false; this.sensitivity = 1; this.invertY = false;
    addEventListener('keydown', e => { const a = KEYS[e.code]; if (!a) return; if (e.code === 'Tab' || e.code === 'Space' || e.code.startsWith('Arrow')) e.preventDefault(); if (!e.repeat) this.press(a); this.usingPad = false; });
    addEventListener('keyup', e => { const a = KEYS[e.code]; if (a) this.release(a); });
    canvas.addEventListener('mousedown', e => { if (!this.locked && this.wantLock) this.lock(); const a = MOUSE[e.button]; if (a && (this.locked || this.fake)) this.press(a); });
    addEventListener('mouseup', e => { const a = MOUSE[e.button]; if (a) this.release(a); });
    addEventListener('mousemove', e => { if (this.locked) { this.mx += e.movementX; this.my += e.movementY; } });
    addEventListener('wheel', e => { this.wheel += Math.sign(e.deltaY); }, { passive: true });
    addEventListener('contextmenu', e => e.preventDefault());
    addEventListener('blur', () => { this.down.clear(); });
    document.addEventListener('pointerlockchange', () => { if (!this.locked) this.onUnlock?.(); });
  }
  get locked() { return document.pointerLockElement === this.canvas; }
  lock() { this.wantLock = true; if (!this.fake) this.canvas.requestPointerLock?.()?.catch?.(() => {}); }
  unlock() { this.wantLock = false; if (this.locked) document.exitPointerLock(); }
  press(a) { if (!this.down.has(a)) this.pressed.add(a); this.down.add(a); }
  release(a) { if (this.down.delete(a)) this.released.add(a); }
  /** held right now */ is(a) { return this.enabled && (this.down.has(a) || this.pad.has(a)); }
  /** went down this frame */ hit(a) { return this.enabled && this.pressed.has(a); }
  /** went up this frame */ up(a) { return this.enabled && this.released.has(a); }
  /** call before the systems: reads the gamepad and builds the move vector (x right, y forward, length <= 1) */
  begin(dt) {
    let x = (this.is('right') ? 1 : 0) - (this.is('left') ? 1 : 0), y = (this.is('forward') ? 1 : 0) - (this.is('back') ? 1 : 0);
    const g = navigator.getGamepads?.().find(p => p?.connected); if (g) {
      const dz = v => Math.abs(v) < .16 ? 0 : (v - Math.sign(v) * .16) / .84, gx = dz(g.axes[0]), gy = -dz(g.axes[1]), now = new Set();
      g.buttons.forEach((b, i) => { if (b.pressed && PAD[i]) now.add(PAD[i]); }); for (const a of now) if (!this.pad.has(a)) this.pressed.add(a); for (const a of this.pad) if (!now.has(a)) this.released.add(a); this.pad = now;
      if (gx || gy || now.size) this.usingPad = true; if (gx || gy) { x = gx; y = gy; } this.mx += dz(g.axes[2]) * 1500 * dt; this.my += dz(g.axes[3]) * 1000 * dt;
    }
    const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } this.move.x = this.enabled ? x : 0; this.move.y = this.enabled ? y : 0;
  }
  /** call after the systems */ end() { this.pressed.clear(); this.released.clear(); this.mx = this.my = this.wheel = 0; }
}
