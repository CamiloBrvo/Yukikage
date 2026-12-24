// Reads public/field.bin in Node, both versions (same as decodeField in src/core/terrain.js, which needs a browser build): interleaved height, path, snow depth, forest floor.
export function decodeField(b) {
  const buf = b.buffer.slice(b.byteOffset, b.byteOffset + b.length), v = new DataView(buf); if (v.getUint32(0) !== 0x594b4632) return new Float32Array(buf);
  const n = v.getUint32(4, true), h0 = v.getFloat32(12, true), st = v.getFloat32(16, true), N = n * n, h = new Uint16Array(buf, 32, N), a = new Uint8Array(buf, 32 + N * 2, N * 3), f = new Float32Array(N * 4);
  for (let i = 0; i < N; i++) { f[i * 4] = h0 + h[i] * st; for (let k = 0; k < 3; k++) f[i * 4 + 1 + k] = a[k * N + i] / 255; } return f;
}
