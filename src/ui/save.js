// The journey, kept in localStorage: position, hour, discovered places, walked parts of the map, learned gestures, and what the acts leave behind (data.play, docs/ACTS.md section 8).
// Walked cells: squares of Save.CELL metres, Save.N by Save.N, wide enough for layout.size. Read a cell with Save.centre(c) only.
const K = 'yukikage.save', CELL = 14; let N = 32;
export class Save {
  constructor(G) { this.G = G; this.t = 0; let d = null; try { d = JSON.parse(localStorage.getItem(K)); } catch { /* unreadable */ } this.exists = !!d?.pos; this.data = { v: 1, pos: null, yaw: 0, hours: null, day: 1, seen: [], hints: [], ...d }; this.walked = new Set(d?.walked ?? []); }
  static get CELL() { return CELL; } static get N() { return N; }
  /** the grid follows the size of the world; cells saved on another grid are carried over */
  fit() { const S = this.G.world?.S; if (!S || this.fitted) return; this.fitted = true; const n = Math.max(32, 2 * Math.ceil(S / CELL / 2)), old = this.data.grid ?? 32; if (this.walked.size && old !== n) { N = old; const c = [...this.walked].map(Save.centre); N = n; this.walked = new Set(c.map(([x, z]) => Save.cell(x, z))); } N = n; this.data.grid = n; }
  has(kind, id) { return this.data[kind].includes(id); }
  add(kind, id) { if (!this.has(kind, id)) this.data[kind].push(id); }
  static cell(x, z) { return Math.floor(x / CELL + N / 2) + N * Math.floor(z / CELL + N / 2); }
  static centre(c) { return [(c % N + .5 - N / 2) * CELL, (Math.floor(c / N) + .5 - N / 2) * CELL]; }
  clear() { this.exists = false; this.walked.clear(); Object.assign(this.data, { pos: null, seen: [], hints: [], day: 1, hours: null, play: null }); try { this.G.play?.reset(); } catch (e) { console.error('[save]', e); } try { localStorage.removeItem(K); } catch { /* private mode */ } }
  update(dt) { const P = this.G.player; if (!P?.pos) return; this.fit(); this.walked.add(Save.cell(P.pos.x, P.pos.z)); if ((this.t += dt) > 5) { this.t = 0; this.write(); } }
  write() {
    const { G } = this, P = G.player; if (!P?.pos || P.dead) return; const p = P.grounded || P.state === 'sit' ? P.pos : P.safe ?? P.pos; try { this.data.play = this.G.play?.store() ?? this.data.play; } catch (e) { console.error('[save]', e); }
    Object.assign(this.data, { pos: [p.x, p.y, p.z].map(v => +v.toFixed(2)), yaw: +P.yaw.toFixed(3), hours: G.sky ? +G.sky.hours.toFixed(2) : null, day: G.sky?.day ?? 1, walked: [...this.walked] }); this.exists = true; try { localStorage.setItem(K, JSON.stringify(this.data)); } catch { /* private mode */ }
  }
}
