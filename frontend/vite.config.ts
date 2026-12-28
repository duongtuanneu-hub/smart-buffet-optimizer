import { fileURLToPath } from "node:url";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
  build: {
    // FastAPI serves this folder, so the page and the API share one origin.
    outDir: "../backend/src/smart_buffet/web",
    emptyOutDir: true,
    assetsInlineLimit: 0, // the page policy has no data: for fonts or scripts
  },
  server: {
    host: "127.0.0.1",
    // The API refuses writes from another origin, so the dev server speaks as the API's own page.
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        headers: { origin: "http://127.0.0.1:8000" },
      },
    },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: "./src/test-setup.ts",
    include: ["src/**/*.test.{ts,tsx}"],
    css: false,
  },
});
