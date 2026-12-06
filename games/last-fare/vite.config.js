// Two pages: the game (index.html) and the standalone end credits (credits.html).
import { resolve } from "node:path";
import { defineConfig } from "vite";

export default defineConfig({
  build: {
    rollupOptions: {
      input: {
        main: resolve(import.meta.dirname, "index.html"),
        credits: resolve(import.meta.dirname, "credits.html"),
      },
    },
  },
});
