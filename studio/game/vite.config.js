import { defineConfig } from 'vite';

// es2022 allows top-level await (used in src/main.js)
export default defineConfig({
  build: { target: 'es2022' },
});
