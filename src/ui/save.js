// The journey, kept in localStorage: position, hour, discovered places, walked parts of the map, learned gestures.
const K = 'yukikage.save', CELL = 14, N = 32;
export class Save {
  constructor(G) { this.G = G; this.t = 0; let d = null; try { d = JSON.parse(localStorage.getItem(K)); } catch { /* unreadable */ } this.exists = !!d?.pos; this.data = { v: 1, pos: null, yaw: 0, hours: null, day: 1, seen: [], hints: [], ...d }; this.walked = new Set(d?.walked ?? []); }
  has(kind, id) { return this.data[kind].includes(id); }
  add(kind, id) { if (!this.has(kind, id)) this.data[kind].push(id); }
  static cell(x, z) { return Math.floor(x / CELL + N / 2) + N * Math.floor(z / CELL + N / 2); }
  static centre(c) { return [(c % N + .5 - N / 2) * CELL, (Math.floor(c / N) + .5 - N / 2) * CELL]; }
  clear() { this.exists = false; this.walked.clear(); Object.assign(this.data, { pos: null, seen: [], hints: [], day: 1, hours: null }); try { localStorage.removeItem(K); } catch { /* private mode */ } }
  update(dt) { const P = this.G.player; if (!P?.pos) return; this.walked.add(Save.cell(P.pos.x, P.pos.z)); if ((this.t += dt) > 5) { this.t = 0; this.write(); } }
  write() {
    const { G } = this, P = G.player; if (!P?.pos || P.dead) return; const p = P.grounded || P.state === 'sit' ? P.pos : P.safe ?? P.pos;
    Object.assign(this.data, { pos: [p.x, p.y, p.z].map(v => +v.toFixed(2)), yaw: +P.yaw.toFixed(3), hours: G.sky ? +G.sky.hours.toFixed(2) : null, day: G.sky?.day ?? 1, walked: [...this.walked] }); this.exists = true; try { localStorage.setItem(K, JSON.stringify(this.data)); } catch { /* private mode */ }
  }
}
