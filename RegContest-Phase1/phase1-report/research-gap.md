# 3. Research Gap Analysis

*Original analysis. The matrix consolidates `paper/references/related_work.md` and `RegContest-Phase1/review-analysis/`.*

## 3.1 The gap, stated precisely

Across the surveyed literature, contestability is addressed either as an *institution-side audit property* (Sudjianto et al. 2026; Wang et al. 2025) or as a *post-hoc, customer-side measurement* (CAS 2025; Toni et al. 2024). No published work enacts contestability as a **by-construction, customer-side, regulation-bound runtime artifact** from which a **provably sound re-decision** can be computed without re-invoking the original model. The intersection of four properties — *by-construction* × *customer-side* × *regulation-bound* × *soundly re-decidable* — is empty.

## 3.2 Research-gap matrix

| Work | Side | Artifact at decision time? | Sound re-decision without model re-invocation? | Regulation-bound? | Gap RegContest fills |
|---|---|---|---|---|---|
| Sudjianto et al. 2026 | Bank | No | No | Partial | Customer-side artifact |
| Wang et al. 2025 (MI9) | Bank | No | No | No | Contestability primitive |
| Mavračić 2025 (Policy Cards) | Both (static) | No | No | Crosswalk only | Runtime decision binding |
| Sudjianto et al. 2022 | Customer (explain) | No | No | FCRA-aware | Contest + re-decision |
| CAS 2025 | Customer | Score only | No | No | By-construction enactment |
| Toni et al. 2024 | Customer | No | No | No | Finance instantiation + proof |
| Toni et al. 2025 | Customer | No | No | No | Decision-time validity encoding |
| Kao 2026 / ZKMLOps | Both | Cryptographic | No | No | The artifact to verify |
| **RegContest** | **Both** | **Yes** | **Yes (region) + escalation** | **Yes (RBI §6 in code)** | — |

## 3.3 Why the soundness claim is non-trivial (the de-circularisation)

A naive reading of "a re-decision consistent with the model's output, computed without re-invoking the model" is **circular**: counterfactuals are computed by querying the model, so replaying a stored counterfactual is trivially model-free and proves nothing. The contribution becomes meaningful only when re-decisioning is defined over a *region* rather than over stored points:

- **Hard credit-policy predicates are predominantly monotone thresholds** (e.g., FOIR ≤ 0.50, CIBIL ≥ a floor, tenure ≥ a minimum). For a contestation that moves an input monotonically toward satisfying a violated hard constraint, the predicate's truth is determined analytically over an entire interval — from the artifact alone, for the whole region, not a single point.
- **Training the scoring model under monotonicity constraints** on policy-relevant features fixes the direction of the model's response to those features. Re-decisioning over a monotone region of those features is then sound by the model's own structure.
- **Outside** the union of these regions, the runtime must — and does — escalate.

This converts a circular assertion into two defensible results: *soundness on the re-decidable region* and *completeness of escalation* outside it (formalised in `algorithms.md`).

## 3.4 Genuineness and timeliness of the gap

The gap is genuine: it is visible directly in the matrix, where the bottom row's properties are jointly satisfied by no prior work. It is also timely — the volume of 2025–2026 agentic-governance literature indicates an active research front, which raises the risk of concurrent discovery. This motivates an early priority preprint (Phase-2 plan), independent of the thesis timeline.

## 3.5 Relationship to the designated base works (GL replication requirement)

Per the Great Learning Phase-1 model, two base works are designated and reproduced as baselines: **CAS** (post-hoc contestability scoring) and **Sudjianto et al. 2026** (bank-side governance). RegContest's by-construction artifact and soundness guarantee constitute the measured delta over these baselines, with the novelty extension reserved for Phase-2.
