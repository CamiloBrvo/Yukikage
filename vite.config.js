import { defineConfig } from 'vite';
// hmr is off on purpose: several people edit at once, and a reload in the middle of a test ruins it. Refresh by hand.
export default defineConfig({
  base: './',
  build: { target: 'es2022', cssMinify: false, chunkSizeWarningLimit: 1500 },
  server: { hmr: false, watch: { ignored: ['**/blender/**', '**/docs/**', '**/tools/**'] } },
});
