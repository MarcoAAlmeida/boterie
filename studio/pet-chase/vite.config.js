import { defineConfig } from 'vite';

// base './' so the build works from any sub-path (jaime.stream/atelier-room/).
export default defineConfig({
  base: './',
  build: { target: 'es2022' }, // top-level await in main.js
});
