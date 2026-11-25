import { defineConfig } from 'vite';
import { resolve } from 'node:path';
import { Compiler } from 'inkjs/full';

// .ink dialogue files compile to ink's JSON at build time (and on save in dev);
// the page only ships the small runtime (`import { Story } from 'inkjs'`).
function ink() {
  return {
    name: 'ink',
    transform(src, id) {
      if (!id.endsWith('.ink')) return null;
      const compiler = new Compiler(src);
      let story;
      try { story = compiler.Compile(); } catch { /* errors are collected below */ }
      if (compiler.errors.length || !story) this.error(`${id}\n${compiler.errors.join('\n') || 'ink compile failed'}`);
      for (const w of compiler.warnings) this.warn(`${id}: ${w}`);
      return { code: `export default ${JSON.stringify(story.ToJson())};`, map: null };
    },
  };
}

// base './' so the build works from any sub-path (jaime.stream/hub/).
export default defineConfig({
  base: './',
  plugins: [ink()],
  build: {
    target: 'es2022',
    rollupOptions: { input: { main: resolve(import.meta.dirname, 'index.html'), kit: resolve(import.meta.dirname, 'kit.html') } },
  },
});
