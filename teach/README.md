# teach/ — RegContest explained, from 10th-grade overview to deep course

Self-contained teaching material (plain HTML, open in any browser). No build step,
no external assets, no internet needed.

## Level 1 — the overview (~2 hours)

| File | What it teaches |
|---|---|
| `index.html` | Start here — the story hook, the cast of characters, and the learning path |
| `mtech.html` | **Part 1 — Build it**: the M.Tech project (storyline, user journey, the artifact, the no-model re-decision trick, Phase-1/2 results, alternatives) |
| `ieee.html` | **Part 2 — Prove it**: the IEEE research track in `ieee/` (real datasets, seeds & CIs, C1/C2 theory, threat model, the integrity rule, the road to a Tier-1 paper) |

## Level 2 — the Decision Course (~18–22 hours)

`course/` — nine units, **48 decision files**. Where the overview says *what*, the
course says *why this and not that*. Each decision file has the same seven parts:
context → the options on the table → what happens if you pick each one → the choice
and its reasons → committed evidence → reversal test → a lab you do yourself.

| File | Unit |
|---|---|
| `course/index.html` | Syllabus, method, and the master ledger of all 48 decisions |
| `course/unit1.html` | Choosing the battlefield (D1–D5) |
| `course/unit2.html` | The artifact — anatomy of a promise (D6–D12) |
| `course/unit3.html` | The re-decision engine (D13–D18) |
| `course/unit4.html` | Phase-2 — growing the region (D19–D24) |
| `course/unit5.html` | Engineering honestly (D25–D29) |
| `course/unit6.html` | Going scientific (D30–D34) |
| `course/unit7.html` | The theory decisions (D35–D39) |
| `course/unit8.html` | Adversaries and integrity (D40–D43) |
| `course/unit9.html` | The meta-game, final exam, and capstone (D44–D48) |

## Evidence discipline

Everything in `course/` is tagged:

- **MEASURED** — a committed, seeded run in this repository produced the number
  (Phase-1/2 reports; `ieee/experiments/results.json`).
- **REASONED** — engineering judgment, argued from principles, never dressed as data.
- **PLANNED / NOT RUN** — declared future work; the course never describes its outcome
  as if it happened.

Two results in Unit 7 are reported as **contradicting** the expected story (the
extraction experiment's global metric, and greedy placement losing to uniform at large
k), together with the pre-declared plan for each. The E7 human study is labeled *not
run* everywhere it appears.

This folder is explanatory only. It reads from both tracks and writes to neither, so
the M.Tech record and the `ieee/` isolation rules are untouched.
