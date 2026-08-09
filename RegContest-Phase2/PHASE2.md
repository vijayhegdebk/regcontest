# RegContest — Phase-2 Implementation

Phase-2 scope comes from the ESA deck's "Limitations & Phase-2" slide
([`../RegContest-Phase1/esa/esa-ppt.md`](../RegContest-Phase1/esa/esa-ppt.md),
slide 13; `../scripts/build_esa_final_deck.js`, slide 16). This document traces
every ESA item to code, tests and measured evidence. All numbers below are real
measurements from `python scripts/eval.py` on synthetic data (disclosed
methodology) — none are targets or hypotheses.

> **Code lives in [`../regcontest-vertical-slice/`](../regcontest-vertical-slice/).**
> All code, test, script and result paths below are relative to that folder.

## Traceability: ESA slide-13 item → implementation

| # | ESA Phase-2 item | Implementation | Evidence |
|---|---|---|---|
| 1 | **Enlarge the re-decidable region** (reduce escalation) | Score-certificate lattice: `regcontest/certificates.py` + two-sided bounds in `regcontest/redecision.py` (mode `certificates`, default). Artifact v0.2 carries `score_certificates` + `decision_cutoffs`. | E4 escalation rate **72.9% → 17.9%** (−55.1 pts), still **0** unsound auto-decisions in both modes (`eval_results.json`). Tests: `test_phase2.py` §1. |
| 2 | **Policy-relevance drift detector** | `regcontest/drift.py` — policy-bundle / clause-threshold / model-version / temporal-validity drift, graded `valid / degraded / stale`; `redecide(..., current=...)` escalates stale artifacts. Operationalises Toni et al. 2025. | Tests: `test_phase2.py` §2 (threshold drift blocks replay; expiry degrades). Demo step 6. |
| 3 | **Multi-agent decision flows** | `regcontest/flows.py` — typed agent pipeline (intake → policy → scoring → adjudication) with per-agent provenance (`agent_trace` in the artifact) and trace-completeness check. *Scoped honestly: deterministic steps, outcome bit-identical to the single pipeline; no autonomy claim.* | Tests: `test_phase2.py` §3. Demo step 9. |
| 4 | **Cryptographic (ZKP) verifiability** | Pre-ZKP step as planned ("ZKP-amenable"): Merkle commitment + selective disclosure — `regcontest/merkle.py`, `assembler.disclose()/verify_disclosure()`, signed `merkle_root` in the artifact, `GET /v1/artifacts/{id}/disclose/{field}`. Zero-knowledge predicates remain future work. | Tests: `test_phase2.py` §4 (round-trip on every field; forgeries rejected). Demo step 7. |
| 5 | **Second use case beyond personal loans** | Manifest abstraction `regcontest/manifests.py` (features, monotone directions, metrics, hard clauses, cutoffs, evidence catalog) + card-limit-change manifest run end-to-end through the *same* pipeline: decision → gated artifact → sound model-free re-decision. | Tests: `test_phase2.py` §5 (incl. 300 randomized oracle checks). Demo step 8. |
| 6a | **User study (E7)** | Pre-registered protocol only (requires human participants): [`e7_user_study_protocol.md`](e7_user_study_protocol.md) (this folder). Mechanical half (E6) implemented: `scripts/eval_recourse.py`. | E6 (`eval_recourse_results.json`): artifact recourse 100% quantified / 100% oracle-verified flips / 100% evidence-mapped vs 0/0/0 for the post-hoc reason-code baseline. |
| 6b | **Real-bank integration** | Out of scope for the M.Tech (no bank deployment; stated in the plan §4.4 as a non-claim). Not attempted. | — |

## Phase-1 claims-audit items closed (from [`../RegContest-Phase1/review-analysis/claims-status.md`](../RegContest-Phase1/review-analysis/claims-status.md))

| Audit item | Status now |
|---|---|
| #4 per-stage latency breakdown | ✅ `E1b_per_stage_ms` in `eval_results.json` (CF search dominates at ~54 ms p50; signing 0.2 ms) |
| #5 Locust load claim (overclaim) | 🟡 `scripts/locustfile.py` + `make load` added; **the 100-user/30-min run has still not been executed** — decks must keep the "single-process eval" wording until it is |
| #9 E6 recourse quality | ✅ `scripts/eval_recourse.py` + results (above) |
| #11 E2 speed-up vs full re-run | ✅ `E2_redecision_vs_rerun`: 0.83 ms vs 1.01 ms p50 (1.2×). Honest note: this slice's model is fast, so the *latency* gap is small — the claim that matters is `model_invoked: false`, i.e. re-decision needs no model access at all |
| #16 `make demo` / `make eval` | ✅ `Makefile` added (demo / eval / eval-recourse / test / train / serve / load) |
| #17 backup screencast | ⛔ human task — record once the demo is frozen |
| #18 30-min stability run | ⛔ pending the Locust run |

## Soundness note (what changed in the theorem's terms)

Phase-1's re-decidable region was the union of witness upper-sets: auto-APPROVE
only when the contested point dominates a verified counterfactual witness, and
only for approval-direction changes. Phase-2 replaces the witness test with
certificate lattice bounds: every generation-time-verified point `c` gives
`score(x') ≥ score(c)` when `x'` dominates `c`, and `score(x') ≤ score(c)` when
`c` dominates `x'` (assumption A3, monotone model). If the bounds pin the
decision band, the runtime auto-decides — approve, manual-review or reject, in
either direction of change. Everything else still escalates, so Theorem 2
(escalation completeness) is preserved while R(A) is strictly enlarged; E4 now
measures both regions side by side, and the randomized oracle checks
(`test_phase2.py`) cover multi-feature and adverse-direction contestations.

Model calls still happen **only** at artifact-generation time (certificate
construction); `redecision.py` continues to import no model.

## Artifact v0.2 (delta over v0.1)

New optional fields — v0.1 artifacts remain readable; the runtime falls back
to witness mode when `score_certificates` is absent:

- `score_certificates`: the certificate lattice (points + verified scores)
- `decision_cutoffs`: approve/review bands the bounds are tested against
- `agent_trace`: per-agent provenance when decided via `flows.run_flow`
- `merkle_root`, `merkle_root_signature`: selective-disclosure commitment
- `Clause.metric_id` / `Clause.op`: lets the runtime re-evaluate any manifest
  metric analytically (needed for the second use case)

## Presenting Phase-2

- **Deck:** `presentations/esa2/RegContest_Phase2_ESA.pptx` (rebuild:
  `node scripts/build_esa2_deck.js`)
- **Interactive demo:** `presentations/esa2/RegContest_ESA2_Demo.html`
  (open in a browser; no server needed)
- Both must be transferred into the Olympus ESA template before submission
  (GL requirement R2-2 applies to the deck).

## Running Phase-2

From `regcontest-vertical-slice/`:

```bash
make demo           # 9-step story incl. all Phase-2 features
make eval           # E1, E1b, E2, E3, E4 (both modes), E5
make eval-recourse  # E6
make test           # 24 tests (10 Phase-1 + 14 Phase-2)
```
