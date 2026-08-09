# RegContest repo — working rules for Claude

## Two tracks — MANDATORY track check on every enhancement prompt

This repo contains two strictly separated tracks:

1. **M.Tech thesis track** — everything outside `ieee/`: Phase-1/2 ESA submissions, reports,
   decks, `regcontest-vertical-slice/`, `conference-paper/`, `paper/`, `presentations/`,
   `scripts/`, `RegContest-Phase*/`. This is the submitted/graded academic record.
2. **IEEE track** — everything inside `ieee/` (roadmap: `ieee/ROADMAP.md`). New research work:
   Tier-1 paper push, theory, experiments, human study, deployment.

**Rule: whenever the user asks for any enhancement, fix, experiment, document, figure, or code
change and does NOT explicitly name the track, STOP and ask first** (use AskUserQuestion when
available): *"Should this go to the existing M.Tech thesis track or the IEEE track (`ieee/`)?"*
Do not guess from context; do not start work before the answer. If the user names the track in
the prompt, proceed without asking.

## Isolation rules

- All IEEE-track work happens **only inside `ieee/`**. Code is forked (`regcontest-vertical-slice/`
  → `ieee/slice/`, `conference-paper/regcontest-ieee/` → `ieee/paper/`) — copy, never move.
- Never modify M.Tech-track files for IEEE purposes. Reading/copying from them is fine.
- M.Tech-track edits (if the user picks that track) must not depend on or import from `ieee/`.

## Project-wide policies (both tracks)

- **Honesty guardrail:** never present targets/plans as results; never claim load-testing,
  user-study, or deployment evidence that does not exist; every reported number must trace to a
  committed, seeded run (see `RegContest-Phase1/review-analysis/claims-status.md`).
- Runnable M.Tech code: `regcontest-vertical-slice/` (venv at `.venv`, use
  `.venv/Scripts/python.exe`; `make demo|eval|test`).
- LaTeX: portable TinyTeX at `D:\tmp\texlive\TinyTeX` — never run `tlmgr update --self`
  (it deletes `bin/`).
- `webapp/src/content/` mirrors repo markdown — doc edits need the mirror synced or regenerated.
- Planning history: `planning/paper_9plus_plan.md`, `planning/tier1_6month_roadmap.md`, and
  `planning/tier1_phd_programme.md` are superseded by `ieee/ROADMAP.md` (kept as archived
  references).
