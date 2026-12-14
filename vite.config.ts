import path from "node:path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "src"),
    },
  },
  clearScreen: false,
  server: {
    port: 1420,
    strictPort: true,
    host: "127.0.0.1",
    watch: {
      // Cargo output; watching it on Windows fails with EBUSY during `tauri dev` builds.
      ignored: ["**/src-tauri/**"],
    },
  },
  build: { target: "es2021", outDir: "dist" },
});