// Loads ALL mirrored markdown (recursive, raw) + manifest from scripts/sync-content.mjs.
import manifest from "../content/manifest.json";

const raw = import.meta.glob("../content/**/*.md", { query: "?raw", import: "default", eager: true });

export { manifest };

export function getDoc(id) {
  return raw[`../content/${id}.md`] ?? null;
}

export function docMeta(id) {
  return manifest.find((d) => d.id === id) ?? null;
}

export const docCount = manifest.length;

// Build a nested folder tree from the flat manifest of { id, path, title }.
export function buildTree() {
  const root = { name: "", path: "", dirs: new Map(), files: [] };
  for (const m of manifest) {
    const parts = m.path.split("/");
    const file = parts.pop();
    let node = root;
    const acc = [];
    for (const p of parts) {
      acc.push(p);
      if (!node.dirs.has(p)) node.dirs.set(p, { name: p, path: acc.join("/"), dirs: new Map(), files: [] });
      node = node.dirs.get(p);
    }
    node.files.push({ id: m.id, title: m.title, name: file });
  }
  return root;
}

// Count files under a node (recursive) — for folder badges.
export function countFiles(node) {
  let n = node.files.length;
  for (const d of node.dirs.values()) n += countFiles(d);
  return n;
}
