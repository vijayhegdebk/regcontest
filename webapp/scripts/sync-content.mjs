// Dynamically mirrors EVERY markdown file in the repo into the app (src/content),
// preserving folder structure, and copies the data/validation result JSON into src/data.
// Runs automatically before `dev` and `build`. Add a .md anywhere -> it shows up in the portal.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP = path.resolve(__dirname, "..");
const REPO = path.resolve(APP, "..");
const CONTENT = path.join(APP, "src", "content");
const DATA = path.join(APP, "src", "data");

// Directory names skipped anywhere in the tree.
const SKIP_DIRS = new Set([
  "node_modules", ".venv", ".git", "dist", "build", ".pytest_cache",
  "__pycache__", ".vite", "venv", ".next",
]);
// Absolute paths skipped (generated content must not mirror itself).
const SKIP_ABS = new Set([path.join(APP, "src", "content"), path.join(APP, "dist")]);

function walk(dir, acc) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const abs = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (SKIP_DIRS.has(entry.name) || SKIP_ABS.has(abs)) continue;
      walk(abs, acc);
    } else if (entry.isFile() && entry.name.toLowerCase().endsWith(".md")) {
      acc.push(abs);
    }
  }
  return acc;
}

function titleOf(absPath, relPath) {
  const txt = fs.readFileSync(absPath, "utf8");
  const m = txt.match(/^\s*#\s+(.+?)\s*$/m);
  if (m) return m[1].replace(/[`*_]/g, "").trim();
  const base = path.basename(relPath).replace(/\.md$/i, "");
  return base.replace(/[-_]/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

// Fresh content dir each run so deleted files don't linger.
fs.rmSync(CONTENT, { recursive: true, force: true });
fs.mkdirSync(CONTENT, { recursive: true });
fs.mkdirSync(DATA, { recursive: true });

const files = walk(REPO, []).sort();
const manifest = [];
for (const abs of files) {
  const rel = path.relative(REPO, abs).split(path.sep).join("/"); // posix
  const dest = path.join(CONTENT, rel);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.copyFileSync(abs, dest);
  manifest.push({ id: rel.replace(/\.md$/i, ""), path: rel, title: titleOf(abs, rel) });
}
fs.writeFileSync(path.join(CONTENT, "manifest.json"), JSON.stringify(manifest, null, 2));

// Result JSON for the Results pages (explicit — not markdown).
const JSON_FILES = [
  ["regcontest-vertical-slice/eval_results.json", "eval_results.json"],
  ["regcontest-vertical-slice/eval_recourse_results.json", "eval_recourse_results.json"],
  ["data/fidelity_results.json", "fidelity_results.json"],
  ["data/recalibration_results.json", "recalibration_results.json"],
  ["data/model_comparison_real.json", "model_comparison_real.json"],
  ["data/model_comparison_synth.json", "model_comparison_synth.json"],
];
let jsOk = 0;
for (const [src, name] of JSON_FILES) {
  const abs = path.join(REPO, src);
  if (fs.existsSync(abs)) { fs.copyFileSync(abs, path.join(DATA, name)); jsOk++; }
  else if (!fs.existsSync(path.join(DATA, name))) fs.writeFileSync(path.join(DATA, name), "{}");
}

console.log(`sync-content: ${manifest.length} markdown docs mirrored, ${jsOk} result files -> src/`);
