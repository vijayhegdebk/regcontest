import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "..");
const GENERATED = path.join(__dirname, "src", "content");

// Re-mirror repo markdown into the app whenever a .md is added/removed/changed during dev,
// so new docs appear live without restarting the dev server.
function repoDocsSync() {
  let timer;
  const resync = (server) => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      spawnSync("node", ["scripts/sync-content.mjs"], { cwd: __dirname, stdio: "inherit" });
      server.ws.send({ type: "full-reload" });
    }, 150);
  };
  return {
    name: "repo-docs-sync",
    apply: "serve",
    configureServer(server) {
      server.watcher.add(path.join(REPO, "**/*.md"));
      const handle = (file) => {
        if (!file.endsWith(".md")) return;
        if (file.startsWith(GENERATED)) return;            // ignore our own generated copies
        if (file.includes("node_modules") || file.includes(`${path.sep}.venv${path.sep}`)) return;
        resync(server);
      };
      server.watcher.on("add", handle);
      server.watcher.on("unlink", handle);
      server.watcher.on("change", handle);
    },
  };
}

export default defineConfig({
  plugins: [react(), repoDocsSync()],
  base: "./",
  server: {
    port: 5180,
    open: true,
    // The live demo talks to the vertical-slice FastAPI service
    // (`make serve` in regcontest-vertical-slice/, port 8000). Proxying keeps
    // the browser on one origin so no CORS preflight is involved in dev.
    proxy: {
      "/v1": { target: "http://127.0.0.1:8000", changeOrigin: true },
      // v2 journey surface (regcontest/service_v2.py), same service.
      "/v2": { target: "http://127.0.0.1:8000", changeOrigin: true },
    },
  },
  build: { outDir: "dist", emptyOutDir: true },
});
