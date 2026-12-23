// Tiny event bus. Names and payloads are listed in docs/CONTRACT.md.
export class Events {
  constructor() { this.map = new Map(); }
  on(name, fn) { (this.map.get(name) ?? this.map.set(name, new Set()).get(name)).add(fn); return () => this.map.get(name)?.delete(fn); }
  emit(name, data = {}) { for (const fn of this.map.get(name) ?? []) { try { fn(data); } catch (e) { console.error(`[event ${name}]`, e); } } }
}
