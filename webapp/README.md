# RegContest Portal (webapp)

A Vite + React **docs & results portal** — the active project UI. It renders the project markdown
documents and the data/validation results (eval E1–E5, data fidelity, model comparison, claims audit).

> Replaces the scrapped `legacy/` UIs. Purpose: a clean reader for docs + results (not a runtime cockpit).

## Run

```bash
cd webapp
npm install
npm run dev      # http://localhost:5180  (auto-runs content sync first)
```

Build a static bundle:

```bash
npm run build    # -> webapp/dist  (open dist/index.html from any static host)
npm run preview
```

## How content gets in (dynamic — every repo .md)

`npm run dev` / `npm run build` first run **`scripts/sync-content.mjs`**, which **recursively mirrors every
markdown file in the repo** (excluding `node_modules`, `.venv`, `.git`, `dist`, `.pytest_cache`, and the
generated dir) into `src/content/`, preserving folder structure, and writes a `manifest.json`. It also copies
the result JSON (`eval_results.json`, `fidelity_results.json`, `recalibration_results.json`,
`model_comparison_*.json`) into `src/data/`. All copies are git-ignored and regenerated each run.

**Add a `.md` anywhere in the repo and it appears automatically** — no code change. During `npm run dev` a
Vite plugin (`repoDocsSync`) watches the repo and re-mirrors + reloads on add/remove/change. The sidebar shows
the repo as a collapsible **folder tree** (with a filter box); doc count is shown in the sidebar header.
Titles come from each file's first `# heading`.

## Navigation

A **primary nav** in the top bar switches between four sections; the left sidebar is contextual to the
active section:

| Section | Sidebar | Content |
|---|---|---|
| **Portal** | — (full-width hub) | Landing page: headline metrics + section cards |
| **Results** | sub-nav | Overview, Evaluation (E1–E5), Data Fidelity, Model Comparison, Claims Audit |
| **Docs** | full folder tree | Every repo `.md` (filter box, collapsible folders, counts) |
| **Execution** | section anchors | Reproduction commands (environment, data pipeline, eval, portal) |

Add a section by appending to `SECTIONS` in `src/components/Layout.jsx`.

## Structure

```
src/
  components/  Layout (topbar primary-nav + contextual sidebar), DocTree, Markdown
  pages/       Home, Overview, Evaluation, Fidelity, Models, Claims, DocsHome, Doc, Execution
  lib/         docs.js (manifest + raw loader + tree), ui.jsx (Metric/Bar/Badge/Callout)
  content/     synced markdown, full folder structure (generated)
  data/        synced result JSON (generated) + claims.js
```

Stack: React 18, react-router-dom (HashRouter), react-markdown + remark-gfm + rehype-slug. Light/dark theme.
