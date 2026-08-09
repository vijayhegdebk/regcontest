# Legacy UI — archived 2026-06-22

These were the project's earlier UI attempts. They are **archived, not deleted** — kept for reference only.
None are the active interface; a new UI is to be built against the actual requirement.

## What's here

| Path | What it was |
|---|---|
| `index.html` + `portal/` | The multi-file React "Workspace" cockpit (Stripe-restyled). Loads `portal/*.jsx` via in-browser Babel — needs a local server. |
| `portal-new.html` | A self-contained single-file portal variant (ran offline). |
| `ui/` | Original UI workspace notes/README. |

## Why archived

Superseded — the existing UIs did not meet the requirement. Retained so any useful markup, component
patterns, or the synthetic decision/artifact data model (`portal/data.jsx`) can be salvaged for the rebuild.

> Not archived: `design/architecture/RegContest_Architecture.html` — that is an architecture **diagram**
> (a design doc), not the product UI, so it stays in `design/`.
