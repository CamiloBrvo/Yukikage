// Quality levels, a first guess from the graphics chip, and the governor that follows the measured frame time.
export const QUAL = { // mirror: size of the lake reflection relative to the image (0 = sky only) ; lens: background blur
  low: { name: 'low', dpr: .9, shadow: 2048, msaa: 0, steps: 0, ao: 0, cull: .6, snow: .4, tex: 512, grass: .4, mirror: 0, lens: 0, minScale: .65 },
  medium: { name: 'medium', dpr: 1.2, shadow: 3072, msaa: 4, steps: 12, ao: 1, cull: .85, snow: .7, tex: 1024, grass: .7, mirror: .35, lens: 1, minScale: .7 },
  high: { name: 'high', dpr: 1.5, shadow: 4096, msaa: 4, steps: 16, ao: 1, cull: 1, snow: 1, tex: 2048, grass: 1, mirror: .42, lens: 1, minScale: .7 },
};
export const LABEL = { low: 'Basse', medium: 'Moyenne', high: 'Haute' };
export function guessTier(renderer) {
  const gl = renderer.getContext(), x = gl.getExtension('WEBGL_debug_renderer_info'), s = String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
  if (/swiftshader|llvmpipe|software|basic render/i.test(s)) return 'low'; if (/apple m\d|rtx|rx ?[5-9]\d{3}|gtx ?(10[678]0|16\d0)|arc/i.test(s)) return 'high'; return /intel|mali|adreno|powervr/i.test(s) ? 'low' : 'medium';
}
/** Lowers the resolution, then asks for a lower level, when frames stay slow; gives resolution back when there is room. */
export class Governor {
  constructor() { this.reset(); }
  reset() { this.scale = 1; this.slow = this.fast = this.raised = 0; this.wait = 5; }
  /** ms: smoothed frame time. Returns 'scale' | 'down' | null */
  update(dt, ms, q, auto) {
    if (this.wait > 0) { this.wait -= dt; return null; } if (ms > (this.scale > q.minScale + .01 ? 18.2 : 20.5)) { this.slow += dt; this.fast = 0; }   // a little less resolution as soon as 60 images a second are missed; a lower level only when it is really slow
    else { this.slow = Math.max(0, this.slow - dt * 2); this.fast = ms < 17.6 ? this.fast + dt : 0; }
    if (this.slow > 1.8) { this.slow = 0; this.wait = 1.5; if (this.scale > q.minScale + .01) { this.scale = Math.max(q.minScale, this.scale * (ms > 24 ? .87 : .93)); return 'scale'; } if (auto) { this.scale = 1; this.wait = 4; return 'down'; } }
    if (this.fast > 18 && this.scale < 1 && this.raised < 2) { this.fast = 0; this.raised++; this.scale = Math.min(1, this.scale / .93); return 'scale'; } return null;
  }
}
