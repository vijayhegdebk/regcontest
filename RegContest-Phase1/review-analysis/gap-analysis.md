# Gap Analysis — Phase-1

Gaps are split into **compliance gaps** (against guidelines) and **project-quality gaps** (against examiner expectations of research rigour). Each gap: description, evidence, impact, severity, remediation, owner-effort.

---

## Part 1 — Compliance gaps

### G1 — No functional decisioning code at First Review (R1-F6)
**Description.** Rubric expects ~30% Phase-1 code. Current code = portal UI **mock** + repo scaffolding + (in-progress) schema/dataset generator. No runnable decision→artifact path.
**Evidence.** First deck p10 "Current Status — Honest Split" lists schema lock, Pydantic, dataset generator, policy bundle all as *in progress*.
**Impact.** Direct threat to First Review internal marks; cascades to R4-3 (≥50% internal to submit).
**Severity.** HIGH.
**Remediation.** Front-load a vertical slice: Pydantic schema + `POST /decide` that loads a trained XGBoost on the synthetic set and emits a *signed* artifact. That single path credibly constitutes ~30%. Keep the "honest split" slide, but move "schema + /decide" from *in progress* to *works today*.
**Effort.** ~2 focused weeks.

### G2 — No base paper designated (R3-7)
**Description.** GL Phase-1 expects partial/complete replication of a chosen base paper. RegContest is a synthesis; no base paper named.
**Impact.** A GL reviewer can mark the project as not fitting the Phase-1 model.
**Severity.** HIGH (process-fit).
**Remediation.** Designate **CAS (arXiv:2506.01662)** as the primary base paper (contestability measurement) and **Sudjianto et al. 2026** as the secondary (bank-side governance). Phase-1 replication target = reproduce a CAS-style contestability assessment and a Sudjianto-style governance telemetry as **baselines**; RegContest's by-construction artifact is then the measured delta. This satisfies "replicate, then (Phase-2) improve."
**Effort.** Re-framing + implementing CAS scoring as a baseline (~1 week, overlaps with eval).

### G3 — Process logs absent (R3-1, R3-2)
**Description.** No documented weekly guide meetings / guidance calls in the repo.
**Impact.** Audit/attendance compliance; cheap to lose marks on.
**Severity.** MEDIUM.
**Remediation.** Add `meetings/` log (date, attendees, decisions, next deliverables). Backfill known meetings.
**Effort.** Trivial, ongoing.

### G4 — Report not in Overleaf (R3-5), not signed (R4-4)
**Description.** Report drafted in markdown (`phase1-report/`), not yet in the mandated Overleaf, not guide/HoD signed.
**Severity.** MEDIUM.
**Remediation.** Port `phase1-report/phase1-report.md` into the Overleaf project; route for signature near submission.
**Effort.** ~1 day port.

### G5 — Code cadence for Second/Third (R1-S6 80%, R1-T7 100%+demo)
**Description.** Build not started; 80%/100% milestones at risk under 25h/wk.
**Severity.** MEDIUM (future, but plan-dependent).
**Remediation.** Hold the two mandatory de-scopes (`phase1_submission_plan §1.4`): card-limit manifest → stub; ZKP → cut. Protect theorem fortnight.
**Effort.** Plan discipline.

---

## Part 2 — Project-quality gaps (examiner rigour)

### Q1 — Circular soundness theorem (the existential gap)
**Description.** Brief, schema, and **First deck slide 7** state soundness as "model response reconstructible from the tree ⇒ consistent without re-invoking M." If counterfactuals were computed by querying M, replaying them is trivially model-free — the theorem says nothing.
**Impact.** An AI-governance examiner can collapse the entire research contribution in one question. This is the highest-leverage gap in the project.
**Severity.** HIGH.
**Remediation.** Adopt the **region-based theorem** (`phase1_submission_plan §3.3, §9`): characterise the *re-decidable region* via (a) monotone hard-policy predicates and (b) a **monotonicity-constrained XGBoost** model; prove **soundness on the region** + **completeness of escalation** outside it. Propagate into brief, schema (v0.2 note), and decks. Retire the circular wording.
**Effort.** Theorem writing (~1–2 weeks); training-config change (hours).

### Q2 — Monotonic-constraint training missing (prerequisite for Q1)
**Description.** First deck training pipeline trains XGBoost with fixed hyperparameters, no monotone constraints. Without them, Theorem 1 degrades to the trivial claim.
**Severity.** MEDIUM (enables Q1).
**Remediation.** Set `monotone_constraints` on policy-relevant features (income↑, EMI↓, CIBIL↑, tenure↑); verify on a held-out grid.
**Effort.** Hours + verification script.

### Q3 — "Agentic" overclaim
**Description.** Zeroth title "for Agentic Banking Decisions"; brief leans agentic. v1 = one model.
**Severity.** MEDIUM.
**Remediation.** Reframe as "AI banking decisions (agentic-ready)"; reserve agentic for v2. Pre-empt "where's the agent?" with the infrastructure framing.
**Effort.** Wording.

### Q4 — Undefined artifact semantics (`temporal_validity`, `confidence`)
**Description.** Schema fields lack operational definitions; examiner will ask how they're computed.
**Severity.** MEDIUM.
**Remediation.** Define `confidence` = model margin / calibrated probability gap at the counterfactual; `temporal_validity` = horizon from drift profile (cite Toni 2025). Document in schema v0.2 notes.
**Effort.** ~2 days.

### Q5 — Synthetic-data external validity
**Description.** Evaluation runs on synthetic data only; examiner may dismiss.
**Severity.** MEDIUM.
**Remediation.** Disclose generator (already planned, deck p4); add an external-validity check on **German Credit / Home Credit** for *methodology* sanity; never present synthetic metrics as production performance.
**Effort.** ~1 week (overlaps eval).

### Q6 — PII / DPDP handling deferred
**Description.** `inputs` PII handling is a v0.2 open question; banking reviewer will probe DPDP Act.
**Severity.** LOW-MEDIUM.
**Remediation.** State explicit deferral; interim: hash `subject_ref`, keep PII-light inputs, note tokenisation as v0.2.
**Effort.** Documentation now; build later.

### Q7 — Outcome-metric overclaim risk (overturn 10–35%, escalation <5%)
**Description.** First deck p9 lists overturn/escalation target *ranges*. These are plausibility targets but, if presented without the region analysis, invite "how do you know escalation is <5%?"
**Severity.** LOW-MEDIUM.
**Remediation.** Tie escalation rate to the *measured* size of the re-decidable region (E4); present as measured, not assumed.
**Effort.** Eval design (already in `third-review/`).

---

## Part 3 — Missing items (artifacts not yet present that a complete Phase-1 needs)

| Missing item | Needed for | Where it will live |
|---|---|---|
| Functional `/decide` vertical slice | R1-F6, demo | `code/` |
| Monotone-trained model + verification | Q1/Q2 | `code/decision/` |
| CAS baseline implementation | G2/R1-T5 | `code/eval/` |
| Meeting/guidance log | R3-1/R3-2 | `meetings/` |
| Overleaf report | R3-5/R4-4 | Overleaf |
| Schema v0.2 notes (region theorem, semantics, PII) | Q1/Q4/Q6 | `design/schemas/` |
| `make demo` target | R1-T7/R4-6 | repo root |

---

## Gap heat summary

| Severity | Compliance | Quality |
|---|---|---|
| HIGH | G1 (code), G2 (base paper) | Q1 (circular theorem) |
| MEDIUM | G3, G4, G5 | Q2, Q3, Q4, Q5 |
| LOW-MED | — | Q6, Q7 |

**The three that move the needle most:** Q1 (de-circularise), G1 (vertical-slice code), G2 (designate base paper). All three are addressable before/around the Second Review.
