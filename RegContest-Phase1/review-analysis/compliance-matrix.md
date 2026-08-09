# Compliance Matrix — Phase-1

Each guideline requirement (from `requirement-matrix.md`) is checked against **evidence in the current repository**, with status, gap, and action. Status legend:
- ✅ **Met** — evidence exists and is adequate.
- 🟡 **Partial** — evidence exists but incomplete/weak/in-progress.
- 🔴 **Not met** — no adequate evidence yet.
- ⚪ **Future** — due at a later review; not expected now.

Current position assumed: **First Review is the active/imminent review** (Zeroth delivered; First deck exists).

---

## Zeroth Review (delivered)

| Req | Requirement | Evidence | Status | Gap | Action |
|---|---|---|---|---|---|
| R1-Z1 | Title & Abstract | Zeroth deck p1; brief | ✅ | "Agentic" overclaim in title | Reframe title (agentic-ready) |
| R1-Z2 | Introduction | Zeroth deck p2 (problem) | ✅ | — | — |
| R1-Z3 | Literature Survey | `related_work.md`; deck p6 | ✅ | Some citations incomplete | Lock reference list |
| R1-Z4 | Proposed System | Deck p3–5; brief | ✅ | — | — |
| R1-Z5 | Timeline | Deck p8; `24_week_plan.md` | ✅ | Internal vs PES phase naming | Add PES-review mapping |
| R1-Z6 | References | `related_work.md` | ✅ | — | Verify arXiv ids |

## First Review (active/imminent)

| Req | Requirement | Evidence | Status | Gap | Action |
|---|---|---|---|---|---|
| R1-F1 | Title & Abstract | First deck p1; `phase1_submission_plan §10.1–10.2` | ✅ | Title overclaim | Reframe |
| R1-F2 | Architectural Design | First deck p3 (pipelines); `RegContest_Architecture.*`; plan §5 | ✅ | Component-count drift | Canonicalise components |
| R1-F3 | Algorithms / Techniques | First deck p5–8; plan §6 (7 algorithms) | ✅ | Decks omit monotone step | Add monotonic constraint |
| R1-F4 | Expected outcomes | First deck p9; plan §10.16 | ✅ | — | — |
| R1-F5 | References | `related_work.md` | ✅ | — | Lock list |
| R1-F6 | **30% code implementation** | Portal UI mock; schema/dataset *in progress* (deck p10) | 🔴 | **No functional decisioning code** | Front-load schema+`/decide` slice; present honest split + designate UI mock + scaffolding as partial |

> **R1-F6 is the binding compliance risk for the First Review.** The "honest split" slide is the correct tactic, but the rubric expects runnable code. See `gap-analysis.md` G1 and `approval-readiness.md`.

## Second Review (upcoming — package prepared in `second-review/`)

| Req | Requirement | Evidence | Status | Gap | Action |
|---|---|---|---|---|---|
| R1-S1 | Title & Abstract | plan §10.1–10.2 | ✅ | — | Reuse |
| R1-S2 | Detailed Algorithm Design | `second-review/detailed-algorithm-design.md` | 🟡 | Design ready; not yet code-backed | Implement Algorithms 1–7 |
| R1-S3 | Contribution of candidate | `second-review/candidate-contribution.md` | 🟡 | Needs theorem-fix landed | De-circularise then claim |
| R1-S4 | Results (intermediate) | `second-review/intermediate-results-plan.md` | ⚪ | No results yet (must not fabricate) | Run E1/E3/E5 on synthetic data |
| R1-S5 | References | `phase1-report/references.md` | ✅ | — | — |
| R1-S6 | **80% code** | — | 🔴 | Not started | Execute weeks 5–12 build |

## Third Review (upcoming — package prepared in `third-review/`)

| Req | Requirement | Evidence | Status | Gap | Action |
|---|---|---|---|---|---|
| R1-T1 | Title & Abstract | plan §10 | ✅ | — | — |
| R1-T2 | Overall Design | `third-review/third-review-ppt.md`; plan §5,§10.11 | 🟡 | Pending build completion | — |
| R1-T3 | Experimental Results | `third-review/experimental-results-framework.md` | ⚪ | No results yet | Execute E1–E6 |
| R1-T4 | Performance Evaluation | `third-review/performance-evaluation-framework.md` | ⚪ | — | Execute |
| R1-T5 | Model Comparison | `third-review/model-comparison-framework.md` | 🟡 | Baseline = CAS/post-hoc defined; RegContest is not a model-accuracy competition (frame carefully) | Build comparison on contestability axes |
| R1-T6 | References | `phase1-report/references.md` | ✅ | — | — |
| R1-T7 | **100% code + Demo** | Portal mock + `third-review/demo-plan.md` | 🔴 | Build incomplete | Complete build; `make demo` |
| R1-T8 | Journal draft | `journal-draft/*` | 🟡 | Draft scaffolded; no results | Fill with real results pre-submission |

## ESA (Phase-1 external — package in `esa/`)

| Req | Requirement | Evidence | Status | Gap | Action |
|---|---|---|---|---|---|
| R2-1 | Two GL panel members | (process) | ⚪ | n/a | — |
| R2-2 | Olympus ESA PPT template | `esa/esa-ppt.md` (content; not template-formatted) | 🟡 | Must port content into the official Olympus template | Obtain template; transfer |
| R2-3 | PPT + code walkthrough/demo | `esa/demo-script.md`, `esa/code-walkthrough.md` | 🟡 | Demo depends on build | Complete build |
| R2-4 | Answer panel Qs | `esa/viva-questions.md`, `esa/technical-questions.md` | ✅ (prep) | — | Rehearse |

## Process & governance (throughout)

| Req | Requirement | Evidence | Status | Gap | Action |
|---|---|---|---|---|---|
| R3-1 | Weekly guide meeting, documented | (not in repo) | 🔴 | No meeting log present | Keep a `meetings/` log |
| R3-2 | Guidance call between reviews | (not in repo) | 🔴 | — | Log it |
| R3-3 | Reviews alternate weeks | Plan implies cadence | 🟡 | Align plan dates | Calendarise |
| R3-4 | No two consecutive absences | (process) | ⚪ | — | — |
| R3-5 | Overleaf report maintained | `phase1-report/*` (markdown) | 🟡 | Not yet in Overleaf | Port report to Overleaf |
| R3-6 | Self-troubleshoot | (process) | ✅ | — | — |
| R3-7 | **Base-paper replication** | No base paper designated | 🔴 | Replication target undefined | Designate CAS + Sudjianto 2026; reproduce as baselines |

## Evaluation, submission, publication

| Req | Requirement | Evidence | Status | Gap | Action |
|---|---|---|---|---|---|
| R4-1 | 3 internal + 1 final review | On track (Zeroth+First done/imminent) | 🟡 | — | Keep cadence |
| R4-2 | 400-mark split | (process) | ⚪ | — | — |
| R4-3 | ≥50% internal to submit | Depends on review scores | 🟡 | Code gap threatens internal marks | Close R1-F6 |
| R4-4 | Guide+HoD signed report | Report drafted (markdown) | 🟡 | Not yet signed | Finalise + route for signature |
| R4-5 | On-time submission | (process) | ⚪ | — | — |
| R4-6 | Demonstration | Portal mock + demo plan | 🟡 | Real demo pending build | Complete build |
| R4-7 | Library copy post-viva | (process) | ⚪ | — | — |
| R5-1 | Peer-reviewed publication | `journal-draft/*`; arXiv plan | 🟡 | Draft only | Submit to FAccT/AIES/ICAIF |

---

## Compliance summary (current standing)

| Bucket | ✅ | 🟡 | 🔴 | ⚪ |
|---|---|---|---|---|
| Zeroth | 6 | 0 | 0 | 0 |
| First | 5 | 0 | 1 | 0 |
| Second | 2 | 2 | 1 | 1 |
| Third | 2 | 3 | 1 | 2 |
| ESA | 1 | 2 | 0 | 1 |
| Process | 1 | 2 | 3 | 1 |
| Eval/Pub | 0 | 5 | 0 | 4 |

**Headline:** Zeroth fully compliant; First compliant **except** R1-F6 (code) — the one red that matters *now*. Most other reds are future reviews where reds are expected until the build runs, plus easily-closed process logs (R3-1/2, R3-7).
