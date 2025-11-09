import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react-swc";
import { defineConfig, PluginOption } from "vite";

import sparkPlugin from "@github/spark/spark-vite-plugin";
import createIconImportProxy from "@github/spark/vitePhosphorIconProxyPlugin";
import { resolve } from "path";

const projectRoot = process.env.PROJECT_ROOT || import.meta.dirname;

// https://vite.dev/config/
export default defineConfig({
  base: "./",
  plugins: [
    react(),
    tailwindcss(),
    // DO NOT REMOVE
    createIconImportProxy() as PluginOption,
    sparkPlugin() as PluginOption,
  ],
  resolve: {
    alias: {
      "@": resolve(projectRoot, "src"),
    },
  },
  server: {
    port: 5173,
    strictPort: true, // Fail if port 5173 is not available
    proxy: {
      "/api/twitter": {
        target: "http://localhost:5001",  // Changed from 5000 to 5001
        changeOrigin: true,
        secure: false,
      },
      "/api/polymarket": {
        target: "http://localhost:5001",  // Changed from 5000 to 5001
        changeOrigin: true,
        secure: false,
      },
    },
  },
});
