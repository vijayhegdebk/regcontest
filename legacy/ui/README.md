# `ui/`

The contestability workspace UI — internal cockpit for engineering, MRM, and LOB teams.

## Status

🚧 In progress. Single-file self-contained HTML build coming next.

## Design intent

This UI demonstrates what the *internal* RegContest workspace looks like for the bank's own teams. It is **not** the customer-facing contestation view — that's a smaller surface modelled as a simulator inside this workspace.

## Audience

- **MRM analyst** — checks decision quality dashboards, audits artifacts, investigates drift.
- **LOB owner** (Loans, Cards, Risk) — authors use-case manifests, monitors decisions for their use case.
- **Engineering** — wires up new use cases, manages policy bundles, watches latency.
- **Regulator** (read-only mode, not the primary persona) — audits artifacts on demand.

## Pages

- **Command** — overview dashboard. Decision volume, contestation health, latency budget, drift.
- **Decisions** — full stream of all AI decisions. Filter, search, click into any one.
- **Artifact viewer** — focused view of a single decision and its full contestability artifact. Tabs for the four components plus raw JSON.
- **Contestation** — simulator: pick an appeal option, submit evidence, watch the sub-second re-decision.
- **Manifests** — per-use-case configurations. Shows the platform abstraction.
- **Policies** — policy bundles bound to use cases.
- **Drift & Health** — observability for model drift and counterfactual validity.
- **Documentation** — renders the markdown files in `docs/` and `planning/` and `design/` so the project's documents are accessible from inside the workspace itself.

## How to open (when built)

Double-click `RegContest_UI.html`. No installation, no internet, no dev server. The file contains all dependencies inlined.

## Future migration to Next.js

The HTML build is intentionally structured around React components that can lift cleanly into a Next.js app router project later. When the project graduates beyond M.Tech demo and into a real deployment, follow the migration notes at `ui/MIGRATION.md` (to be written).
