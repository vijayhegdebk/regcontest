# Contribution of the Candidate — Second Review (R1-S3)

**Maps to:** PES Second-Review deliverable "Contribution of the candidate."
**Purpose:** state precisely what *the candidate personally designed and built*, separated from reused components, and separated into research vs engineering — the distinction examiners use to decide whether an M.Tech contribution exists.

**Integrity separation used throughout:**
- **[F] Fact** — exists in the repository now.
- **[A] Assumption** — a stated design assumption.
- **[H] Hypothesis** — a claim to be tested; not yet a result.
- **[FW] Future Work** — explicitly out of Phase-1 scope.

---

## 1. One-paragraph contribution statement

The candidate's contribution is **contestability-by-construction for regulated retail-credit AI**: the design of a decision-time contestability artifact and a **re-decisioning runtime** that produces a customer's re-decision from the artifact alone, together with a **formal characterisation of the region over which that re-decision is provably consistent** with the full decision pipeline (and provable escalation outside it). The reused parts (counterfactual generation, policy evaluation, signing) are integrated, not invented; the *artifact design*, the *region-based soundness argument*, the *RBI §6 binding-in-code*, and the *Indian-realistic evaluation design* are the candidate's own.

## 2. Contribution decomposition

### 2.1 Research contributions (claimable as novelty)

| # | Contribution | Type | Status |
|---|---|---|---|
| RC1 | **Contestability artifact as a by-construction runtime mechanism** (vs post-hoc scoring like CAS or bank-side audit like Sudjianto 2026) | Conceptual + design | [F] schema v0.1; [H] overhead < 100 ms |
| RC2 | **Re-decidable-region soundness + escalation-completeness** via monotone hard-policy predicates and a monotonicity-constrained model | Formal | [F] stated in `phase1_submission_plan §9`; [A] monotone training; [H] 100% inside-region agreement + 0% unsound auto-decisions |
| RC3 | **Typed causal derivation tree with a checkable input-completeness property** on which RC2 rests | Structural | [F] schema; [A] completeness enforced at assembly |
| RC4 | **Clause-level RBI §6 binding enforced in code at assembly time** (mechanical satisfiability, not documentation) | Applied research | [F] `rbi_dl_section_6_mapping.md` (3 enforcement points designed) |

### 2.2 Engineering contributions (claimable as work, not novelty)

| # | Contribution | Reused component |
|---|---|---|
| EC1 | Atomic decision→artifact serving path | FastAPI, Pydantic v2 |
| EC2 | Counterfactual adapter for monotone XGBoost | DiCE-ML (genetic) |
| EC3 | Policy bundle for personal loan | Open Policy Agent / Rego |
| EC4 | Signed, content-addressed audit store | Ed25519, Postgres, CAS filesystem |
| EC5 | Synthetic Indian-retail-credit generator | NumPy/Pandas (design [F]; calibration [A]) |
| EC6 | MRM cockpit demonstration UI | React (portal mock [F]) |

### 2.3 What is explicitly **not** claimed
- ❌ A new counterfactual/XAI technique (DiCE is reused). [F]
- ❌ Operational cost/time reduction *as a result* (motivation only; no bank deployment). [A]
- ❌ Regulatory acceptance (only mechanical satisfiability demonstrated). [A]
- ❌ An agentic system in v1 (single model; agentic is [FW]).
- ❌ Cryptographic verifiability (ZKP-amenable schema only; [FW]).

## 3. Delta over the designated base works (satisfies GL replication framing)

| Base work (designated) | What it does | RegContest delta (candidate's contribution) |
|---|---|---|
| **CAS** (arXiv:2506.01662) | Scores contestability *post-hoc* across 8 properties | Replicate CAS as a **baseline**; RegContest *enacts* contestability at decision time (RC1) and adds soundness (RC2) |
| **Sudjianto et al. 2026** | Bank-side runtime governance | Reproduce governance-telemetry framing; RegContest adds the **customer-side artifact** (RC1) Sudjianto lacks |

Phase-1 replication target [H]: reproduce a CAS-style assessment on the synthetic decisions; Phase-2 novelty = the by-construction delta and the soundness guarantee.

## 4. Evidence of personal authorship (for the panel)
- Schema v0.1 (`design/schemas/`) — authored. [F]
- RBI §6 mapping (`design/regulatory/`) — authored, domain-anchored to Finacle/RBI knowledge. [F]
- Architecture (`design/architecture/`) + pipelines (First deck) — authored. [F]
- Region-based soundness theorem (`phase1_submission_plan §9`) — authored. [F]
- 24-week plan + premortem — authored. [F]

## 5. Contribution maturity vs Second-Review expectation
The Second Review expects "contribution of the candidate" **plus** intermediate results. The *contribution design* is mature (this document); the *intermediate results* are pending real runs (`intermediate-results-plan.md`) and must not be fabricated. The honest position to present: **contribution fully specified; first measured results (E1/E3/E5) in hand or imminent.**
