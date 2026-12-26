import { defineConfig } from "vite";
export default defineConfig({
  base: "./",
  server: { host: "127.0.0.1" },
  preview: { host: "127.0.0.1" },
  build: {
    // scripts/assets.py copies only declared files. Ignore local Python caches, drafts and hidden files.
    copyPublicDir: false,
    target: "es2022",
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("/src/data/course.json")) return "course";
          if (id.includes("node_modules/lucide/")) return "icons";
        },
      },
    },
  },
});
