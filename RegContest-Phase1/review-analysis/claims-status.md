# Review-PPT Claims — Done vs Pending Audit

**Scope:** every claim made in the Third-Review deck (`scripts/build_third_review_deck.js`) checked against
**actual evidence in the repo** — `regcontest-vertical-slice/eval_results.json`, the code, and the data folder.
Compiled 2026-06-21.

**Legend:** ✅ DONE (evidence exists) · 🟡 PARTIAL · ⛔ PENDING (no evidence) · ⚠️ OVERCLAIM (slide says more than the evidence — fix wording or produce evidence before presenting).

> **Update 2026-07-04:** several pending items below were closed by the Phase-2 work —
> #4 per-stage latency (E1b), #9 E6 recourse quality (`scripts/eval_recourse.py`),
> #11 E2 speed-up comparison, #16 Makefile. #5 (Locust) has a `locustfile.py` but the
> 100-user/30-min run is **still not executed** — the wording fix stands. #17 screencast
> and #18 stability run remain open. See `../../RegContest-Phase2/PHASE2.md`.

---

## 1. Status by claim

| # | Deck claim | Evidence | Status |
|---|---|---|---|
| 1 | **Overall design** — offline / online / re-decisioning pipelines | `decision.py`, `assembler.py`, `policy.py`, `counterfactual.py`, `derivation.py`, `redecision.py`, `signing.py` all present | ✅ |
| 2 | **E1 overhead p95 < 100 ms** | `eval_results.json` overhead_p95 = **79.8 ms** | ✅ |
| 3 | **E1 end-to-end < 250 ms** | full_p95 = **81.4 ms** | ✅ |
| 4 | **E1 per-stage budget** (model 140 / OPA 10 / DiCE 40 / sign 8 ms) | `eval.py` measures only model-only vs full — **no per-stage instrumentation** | ⛔ (per-stage) |
| 5 | **"Validated under Locust load (~100 users / 30 min)"** (slide-4 + 8b captions) | **No locustfile in repo**; eval is single-process, n=400 | ⚠️ OVERCLAIM |
| 6 | **E3 inside-region soundness = 100%** | `eval_results` 453/453 = **100%** | ✅ |
| 7 | **E4 escalation, 0 unsound auto-decisions** | `eval_results` unsound = **0**, escalated 478/654 | ✅ |
| 8 | **E5 RBI §6 coverage = 100%** | `eval_results` 361/361 = **100%** | ✅ |
| 9 | **E6 recourse quality** (CF vs post-hoc baseline + CAS) | Deck shows "Result: ‹measure›"; **no E6 code, no baseline dataset** | ⛔ |
| 10 | **Redecision latency, model not invoked** | `eval_results` p95 = **0.95 ms**, model_invoked = false | ✅ |
| 11 | **E2 speed-up vs full re-run** | redecision latency measured, but **no full-rerun comparison number** computed | 🟡 |
| 12 | **Axis A — monotone XGBoost AUC, grid-verified** | Now measured on **real Kaggle data**: monotone AUC **0.9574** (KS 0.92), grid-verified — `data/model_comparison_real.json`. (Old "0.9956" was synthetic monotone-separable → drop it.) | ✅ |
| 13 | **Axis A — LogReg & XGBoost-unconstrained AUC/KS** | **DONE on real data**: LogReg 0.9732 · unconstrained 0.9932 (non-monotone) · monotone 0.9574 → constraint costs **≈3.6 AUC pts**. See `data/model_comparison_report.md` | ✅ |
| 14 | **Axis B — capability comparison table** (status-quo / CAS / Sudjianto / RegContest) | Qualitative, sourced framing | ✅ (descriptive) |
| 15 | **Demo: reject+artifact, verify, inside-region approve, outside-region escalate** | `scripts/demo.py` + redecision proven by E3/E4 | ✅ (logic in code) |
| 16 | **"Runs from a fresh clone (`make demo` / `make eval`)"** | **No Makefile**; scripts exist as `scripts/demo.py`, `scripts/eval.py` | ⚠️ OVERCLAIM |
| 17 | **Backup screencast prepared** | Not in repo | ⛔ (prep item) |
| 18 | **Performance gate — stability: no memory growth over 30-min run** | Not measured | ⛔ |
| 19 | **Ed25519 signing + audit store** | `signing.py` (Ed25519, HMAC fallback), `evidence.py` | ✅ |
| 20 | **RBI §6 enforced in code** | `regulation.py` + §6 gate checked in `eval.py` | ✅ |
| 21 | **Journal paper draft** | `RegContest-Phase1/journal-draft/` (abstract→evaluation) | ✅ (draft) |
| 22 | **Soundness theorem + proof sketch** | `design/` + report sections | ✅ (docs) |
| 23 | **References** | references slide / report | ✅ |

## 2. The headline: what is genuinely DONE

The **core research claims are backed by real measurements**: artifact overhead < 100 ms (79.8), e2e < 250 ms
(81.4), inside-region soundness 100%, **zero** unsound auto-decisions, RBI §6 coverage 100%, sub-ms model-free
re-decision. The end-to-end system, signing, §6 gate, monotone model + grid check, journal draft, and theorem
all exist. **You can present the thesis honestly today.**

## 3. Must-fix BEFORE presenting (wording or quick evidence)

| Item | Fix |
|---|---|
| **#5 Locust claim** | Either run a real Locust test, or change the caption to *"single-process, n=400; sustained load test is Phase-2."* Do not say "validated under load" without a load test. |
| **#16 `make demo`/`make eval`** | Add a 4-line `Makefile` (`demo:` → `python scripts/demo.py`, `eval:` → `python scripts/eval.py`), **or** change slides to the real `python scripts/...` commands. |
| **#12 AUC 0.9956 → replace** | ✅ *Resolved.* Drop the synthetic 0.9956; use the real-data Axis-A table (monotone **0.9574**, unconstrained **0.9932** → −3.6 AUC pts for soundness). `data/model_comparison_report.md`. |
| **"calibrated to RBI/CIBIL"** | Now testable: `data/fidelity_report.md` shows the as-is generator diverges from the Kaggle reference (regime difference). Re-word to name the reference + report the recalibrated JS, or drop the bare "calibrated" assertion. |

## 4. Pending work (Third-Review-complete → ESA / journal)

| Pending | Where it now lands |
|---|---|
| E6 recourse quality + post-hoc baseline | needs the rejection split (`data/README.md` S5) |
| ~~Axis-A LogReg / unconstrained-XGB AUC/KS~~ | ✅ **DONE** on real Kaggle data — `data/model_comparison_report.md` |
| Per-stage latency breakdown | instrument `eval.py` per stage |
| Locust load test + 30-min stability | add `locustfile.py`; sustained run |
| Backup screencast | record once demo is frozen |

## 5. Cross-cutting integrity note (new, from the data work)

The synthetic generator's realism is **now measured, not asserted** (`data/validate_fidelity.py`). Two honest
facts to carry into the viva: (a) against the Kaggle set the as-is synthetic diverges because that set is
large-ticket/asset-backed and its CIBIL is ~uniform (mean 600, vs our ~720 real-world target); (b) fitting the
generator to a named reference collapses JS to ≤ 0.03 (`data/recalibrate.py`). **Claim fidelity against a named
reference, report the JS/KS, never just say "calibrated."** See [`../../data/fidelity_report.md`](../../data/fidelity_report.md).
