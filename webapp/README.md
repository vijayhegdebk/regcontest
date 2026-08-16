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

## Demo section (needs the backend running)

The **Demo** section showcases the end-to-end use case against the *live* vertical-slice service —
nothing on those two pages is mocked, so the backend must be up:

```bash
# terminal 1 — the RegContest service
cd regcontest-vertical-slice
make serve                 # or: python -m uvicorn regcontest.service:app --port 8000

# terminal 2 — the portal
cd webapp
npm run dev                # http://localhost:5180/#/demo/journey
```

Vite proxies `/v1` to `http://127.0.0.1:8000` (see `vite.config.js`), so the browser stays
same-origin. If the service is down, both demo pages say so and print the start command rather
than falling back to fixtures.

Vite also proxies `/v2`, which backs the v2 journey (`regcontest/service_v2.py`).

Three routes, same system, driven by the same API calls:

| Route | Mode | What it shows |
|---|---|---|
| `#/demo/journey` | **A — Guided journey** | Eight narrated steps, application → contest → audit, with a swimlane strip marking which actor is active and a "where RegContest sits" map. Each step displays the live payload from the call that backs it. |
| `#/demo/journey-v2` | **A — Guided journey (v2)** | Fourteen steps. Adds what v1 leaves off screen: the model card and the measured monotone/accuracy trade-off, the agent trace, region enlargement, the drift guard, a **zero-knowledge dominance proof**, the second use case — and a closing panel naming the work that is *not* done. See [`../RegContest-Phase2/PHASE2_V2.md`](../RegContest-Phase2/PHASE2_V2.md). |
| `#/demo/console` | **B — Live console** | The same journey as working screens: a phone-framed customer app (apply, read reasons, contest), the underwriter console (clauses, derivation, appeal path), and the auditor view (verification, RBI §6 map, selective Merkle disclosure). |

v1 is unchanged by v2 — the v2 router is mounted additively and a regression test asserts every
v1 route still behaves identically.

The v2 zero-knowledge step is **on demand** (a button), because building the proof takes ~0.7 s and
verifying it ~0.9 s. That cost is part of the finding — roughly 1,000× the plain re-decision — so
the page reports both numbers rather than hiding the premium behind a page-load spinner.

The demo bank (*Meridian Retail Bank*) and its four applicants are fixtures in
`regcontest-vertical-slice/regcontest/demo.py`. They are **inputs only** — every outcome shown is
produced by the real `decide()` + `generate_artifact()` path, so if the model is retrained the UI
reports the changed outcome instead of silently contradicting the script.

In Mode B you can edit any contest value before submitting. Lowering the change below what the
certificates can prove makes the runtime **escalate** rather than approve — the fail-closed
behaviour is reachable by hand, not just asserted in prose.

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
