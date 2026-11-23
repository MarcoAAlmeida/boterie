import { defineConfig } from 'vite';
import { resolve } from 'node:path';

// base './' so the build works from any sub-path (jaime.stream/hub/).
export default defineConfig({
  base: './',
  build: {
    target: 'es2022',
    rollupOptions: { input: { main: resolve(import.meta.dirname, 'index.html'), kit: resolve(import.meta.dirname, 'kit.html') } },
  },
});
