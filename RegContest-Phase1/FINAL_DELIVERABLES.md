# RegContest — Phase-1 Final Deliverables Index

**Programme:** M.Tech (Data Science), PES University + Great Learning (WE)
**Compiled:** 2026-06-07
**Status:** Phase-1 deliverable set complete. Decks are uploadable; report/journal/prep are submission-ready drafts; code build is the remaining execution work (tracked honestly below).

This is the single entry point to everything produced for Phase-1. Read top to bottom for upload order.

---

## 1. Presentation decks (uploadable `.pptx`)

| Review | File | Slides | Notes |
|---|---|---|---|
| Zeroth (delivered) | `presentations/zeroth_review/RegContest_Zeroth_Review.pptx` | 9 | Original; topic approved |
| **First (corrected)** | `presentations/first_review/RegContest_First_Review_Corrected.pptx` | 11 | **Rebuilt** — region-based soundness (slide 7) + monotone-model prerequisite (slide 5). Original preserved alongside. |
| **Second** | `presentations/second_review/RegContest_Second_Review.pptx` | 8 | Detailed algorithms, contribution, intermediate results |
| **Third** | `presentations/third_review/RegContest_Third_Review.pptx` | 9 | Overall design, results, performance, comparison, demo |
| **ESA** | `presentations/esa/RegContest_Phase1_ESA.pptx` | 9 | Full Phase-1 summary; transfer into the Olympus template if mandated |

Rebuild any deck: `node scripts/build_<first|second|third|esa>_review_deck.js` (or `build_esa_deck.js`). Shared style: `scripts/deck_style.js`.

## 2. Phase-1 report (submission-ready draft)

Master: `RegContest-Phase1/phase1-report/phase1-report.md` (assembles the sections). Sections: abstract, introduction, literature-survey, research-gap, proposed-system, architecture, algorithms, expected-outcomes, references.
**Next step:** port into Overleaf; obtain guide + HoD signatures.

## 3. Journal/workshop paper (draft)

Master: `RegContest-Phase1/journal-draft/journal-paper-draft.md`. Sections: abstract, introduction, related-work, methodology, proposed-evaluation. Target: FAccT / AIES / ICAIF; arXiv preprint at Month 4 for priority.

## 4. Review packages (per PES review)

- `second-review/` — ppt content, speaker notes, detailed algorithm design, candidate contribution, intermediate-results plan, reviewer Q&A.
- `third-review/` — ppt content, experimental-results / performance / model-comparison frameworks, demo plan, reviewer Q&A.
- `esa/` — ppt content, demo script, code walkthrough, viva + technical questions.

## 5. Reviewer preparation

`reviewer-preparation/` — PES, GL, banking-domain, architecture question banks; novelty defence; master thesis defence.

## 6. Review analysis (compliance + gaps)

`review-analysis/` — artifact review, requirement matrix, compliance matrix, gap analysis, approval-readiness. **Start here for the committee's-eye view.**

---

## 7. The three corrections applied across all artifacts

1. **Soundness de-circularised** — region-based theorem (monotone policy + monotonicity-constrained model → sound inside `R(A)`; proven escalation outside) replaces the circular "reconstructible from the tree" wording everywhere, including the rebuilt First Review deck.
2. **"Agentic" overclaim removed** — framed as agentic-*ready* infrastructure for a single-model v1.
3. **Base papers designated** — CAS + Sudjianto 2026, reproduced as baselines (satisfies the GL replication expectation).

## 8. Honest status of code

*(Superseded — original 2026-06-07 text said "not yet built".)* The build is
**done**: the runnable implementation lives in `../regcontest-vertical-slice/`
(schema in Pydantic, `/decide` vertical slice, monotone model + grid
verification, analytic counterfactual witnesses, derivation tree,
re-decisioning runtime, `make demo`/`make eval`, 24 tests). Measured results
are in `eval_results.json` / `eval_recourse_results.json`; the claim-by-claim
audit is `review-analysis/claims-status.md`. **Phase-2** (per ESA slide 13) is
also implemented — see `../RegContest-Phase2/PHASE2.md`. No results
are fabricated in any deliverable.

## 9. Pre-upload / pre-submission checklist

- [ ] Decks reviewed; First Review uses the corrected file.
- [ ] ESA content moved into the Olympus template (if mandated).
- [ ] Report ported to Overleaf; guide + HoD signatures.
- [ ] References verified (resolve all arXiv ids; complete author lists).
- [ ] `meetings/` log present (weekly guide meetings — R3-1/R3-2).
- [ ] Vertical-slice code runnable for the First/Second review demo story.
- [ ] No circular soundness wording remains in any artifact.

## 10. Approval readiness

Current: **68.5/100** (design/framing/eval strong; implementation + one formal claim were the laggards — the claim is now fixed in all artifacts). Achievable **~80%** before ESA via: theorem fix (done in docs+decks), vertical-slice code, base-paper baselines. Full breakdown: `review-analysis/approval-readiness.md`.
