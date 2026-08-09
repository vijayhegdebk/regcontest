# RegContest — Phase-1 M.Tech Submission Plan & Design

**Programme:** M.Tech (Data Science), PES University + Great Learning (WE)
**Phase:** Phase-1 (Research Objective 1)
**Status of implementation at time of writing:** none. This document is a *plan and design*, not a report of completed work.
**Author guardrail:** No experimental results, datasets, model metrics, or evaluation numbers in this document are real. Every quantitative figure is an explicitly-labelled **target** or **hypothesis**, never an observed result. Synthetic data, where recommended, is a disclosed methodology — not fabricated evidence.

This document is organised in the output order you requested:

1. Research Evaluation
2. Gap Analysis
3. Novelty Assessment
4. Architecture Design
5. Algorithm Design
6. Dataset Strategy
7. Experimental Design
8. Complete Phase-1 Report
9. Reviewer Simulation
10. Approval Readiness Assessment

A reader who only wants the committee's-eye critique should read §1, §3, §9, §10. A reader who wants the submission document should read §8.

---

# 1. Research Evaluation (Acting as Thesis Review Committee)

The brief is unusually mature for a Phase-1 starting point — there is a locked-candidate schema, a regulatory mapping, a related-work table, a premortem, and a gated 24-week plan. That maturity is a double-edged sword: it raises the bar reviewers will hold you to, and it means the soft critiques ("your scope is vague") do not apply. The critiques that *do* apply are sharper and more dangerous. I work through your six questions, then state the verdict.

## 1.1 Is the topic sufficiently novel for M.Tech?

**Yes, conditionally.** The novel kernel is not "explain AI credit decisions" (well-trodden) and not "counterfactual recourse" (DiCE, Wachter et al., Ustun et al. own that). The novel kernel is:

> A decision-time artifact that makes a *bounded, model-free re-decision* mechanically possible and provably sound for a characterised region of contestations, with the boundary of that region itself being part of the artifact.

That is a defensible M.Tech-grade contribution **if and only if** the soundness claim is made precise enough to be non-trivial and true. As written in the brief, the soundness theorem is at serious risk of being *circular* — see §1.5 challenge #1 and §9 (theorem critique). Fix that and you have genuine research. Leave it as-is and a sharp reviewer dismantles it in ninety seconds.

## 1.2 Is the contribution technically defensible?

**Partially, today.** Three of your four artifact components are integration of existing tools (DiCE for counterfactuals, OPA/Rego for policy, Pydantic/Ed25519 for the container). That is *engineering*, and you correctly say so in the brief ("the contribution is the integration and the soundness guarantee, not the components"). The defensible research lives in exactly two places:

- **The soundness theorem** on re-decisioning without model re-invocation (the formal contribution).
- **The causal derivation tree** as a *constrained computational-argumentation structure* that is provably complete with respect to the inputs the decision depended on (the structural contribution that the theorem stands on).

Everything else is supporting engineering. This is fine for an M.Tech — but you must *lead* with the two research items and *frame* the rest as enabling infrastructure. If the committee perceives the project as "I wired DiCE to OPA and put a signature on it," you lose. See §3.

## 1.3 Is the problem statement clear?

**Yes.** The 14-day grievance loop, the agent-can't-see-why, the regulatory mandate without a technical pattern — this is crisp, motivated, and grounded in a real domain you know (Finacle). One tightening needed: the problem statement currently conflates two claims — (a) *customers lack a structured handle to contest*, and (b) *the post-hoc loop is expensive and uninformative*. (a) is the research problem; (b) is the business motivation. Keep them separate so the contribution is measured against (a), not (b). You cannot prove a cost reduction in a thesis without a real bank deployment, so do not let (b) leak into your success criteria.

## 1.4 Is the scope achievable in 6 months (≈600 h, 25 h/wk, full-time job)?

**Tight but achievable, with two mandatory cuts.** The 24-week plan is realistic *if* you treat the following as non-negotiable de-scopes:

- **Cut the Card-Limit-Change second manifest to a pure schema stub.** The brief already calls it a "mock manifest… without being fully exercised." Hold that line. Building two working manifests is the single most likely cause of running out of time.
- **Cut ZKP / cryptographic verifiability entirely from Phase-1.** It is correctly v2 in the brief. Do not let "ZKP-amenable design" cost you any implementation hours; an Ed25519 signature is sufficient for v1 and the schema is already amenable.

Residual risk: the **formal theorem + proof sketch** (Week 8) competing with **core decisioning build** (Weeks 9–10). These are different cognitive modes. Budget the theorem as its own protected fortnight; do not interleave.

## 1.5 What will reviewers challenge? (the five that actually matter)

1. **"Your soundness theorem is circular."** If re-decisioning only returns the answer you pre-computed when you generated the counterfactual (which required querying M), then "sound without re-invoking M" is trivially true and says nothing. **This is the existential critique.** Mitigation: characterise a *re-decidable region* larger than the pre-computed points, using monotone policy predicates and (recommended) a monotonicity-constrained model, so re-decisioning *generalises* and the theorem has content. Fully developed in §3.3, §5 (Algorithm 6), §9.
2. **"Where is the 'agentic' system?"** v1 is one XGBoost model. The brief leans on agentic-AI motivation. Reviewer: "so a function call, not an agent." Mitigation: in Phase-1, frame the work as *contestability infrastructure that agentic systems will need*, demonstrated on a single-model decision. Do not claim an agent you do not have. (Premortem #2.)
3. **"Synthetic data invalidates your evaluation."** Mitigation in §6: disclose the generative process, anchor marginals to public aggregate statistics, and validate the *methodology* on a real public dataset (German Credit / Home Credit) so the synthetic set is used for *domain realism of counterfactuals*, not for headline performance claims.
4. **"Your regulatory claim is cosmetic."** Mitigation already in the repo: RBI §6 mapped clause-by-clause to artifact fields, enforced as a runtime assertion at artifact-assembly time (not just documentation). Keep that enforcement in code (Premortem #6).
5. **"This is engineering, not research."** Mitigation: §3 novelty table + the theorem. Lead with the theorem in every review.

## 1.6 Is the research gap genuine?

**Yes.** The gap is real and well-evidenced by your own related-work table: bank-side runtime governance (Sudjianto 2026, MI9) produces audit trails *for the bank*; contestability literature (CAS, Toni) *measures or argues for* contestability *post-hoc*; nobody *enacts* contestability as a by-construction runtime artifact bound to a named regulation. The intersection — *by-construction* × *customer-side* × *regulated banking* × *soundly re-decidable* — is empty in the literature. The one risk is temporal: this is a hot area (Premortem #9). The arXiv-preprint-at-Month-4 mitigation is correct; treat it as a hard deadline, not an aspiration.

## 1.7 Committee verdict

| Dimension | Assessment |
|---|---|
| Novelty | Sufficient **if** the theorem is de-circularised. Otherwise marginal. |
| Technical defensibility | Defensible once research vs engineering is cleanly separated and led-with. |
| Problem clarity | Strong. |
| 6-month feasibility | Achievable with the two mandatory cuts. |
| Research-gap genuineness | Genuine; main threat is being scooped. |
| **Overall Phase-1 prognosis** | **Approvable, high probability, conditional on §3.3 theorem sharpening and honest agentic framing.** |

---

# 2. Project Decomposition

## 2.1 Research Problem

Regulated banking AI decisions (specifically Indian retail personal-loan adjudication) are contestable *in law* (RBI Digital Lending Guidelines §6; EU AI Act Art. 86; US FCRA) but not *in mechanism*: there exists no published technical pattern that, at decision time, emits a self-contained structure enabling a customer to contest the decision and obtain a correct re-decision in bounded time without re-running the original model. The result is a slow, costly, uninformative post-hoc grievance loop.

## 2.2 Research Questions

- **RQ1 (Constructibility).** Can a self-contained, machine-verifiable contestability artifact be generated atomically with a credit decision at acceptable runtime overhead?
- **RQ2 (Soundness).** Under what precisely-characterised conditions can a re-decision be computed from the artifact alone, such that it is provably consistent with what the original decision pipeline would have produced on the contested inputs — and outside those conditions, can the runtime be proven to escalate rather than emit an unsound decision?
- **RQ3 (Regulatory bindability).** Can each obligation of a concrete regulatory clause (RBI DL §6) be mapped to an artifact field and mechanically enforced at assembly time?
- **RQ4 (Recourse quality).** Are the artifact's counterfactuals actionable and domain-valid in the Indian retail-credit context, relative to a post-hoc baseline?

## 2.3 Research Objectives

- **O1.** Design and lock a contestability-artifact schema (v0.1) and implement it as typed models.
- **O2.** Implement an end-to-end decisioning pipeline (model + policy engine) for personal-loan adjudication that emits an artifact with every decision.
- **O3.** Define and implement the Re-Decisioning Runtime, including its escalation boundary.
- **O4.** State and prove (sketch) the soundness/escalation-completeness theorem over a characterised re-decidable region.
- **O5.** Map RBI DL §6 to artifact fields with runtime enforcement.
- **O6.** Design (Phase-1) and later execute (Phase-2) an evaluation of overhead, soundness, traceability, and recourse quality.

## 2.4 Hypotheses

- **H1.** Artifact generation adds < 100 ms p95 overhead over model inference. *(target, to be tested)*
- **H2.** For all contestations inside the re-decidable region, the runtime's re-decision equals the full-pipeline re-decision; for all contestations outside it, the runtime escalates (zero unsound auto-decisions). *(to be tested empirically and argued formally)*
- **H3.** Every RBI DL §6 clause has a non-empty, satisfied artifact field for every emitted artifact (100% mapping coverage). *(to be tested)*
- **H4.** Artifact counterfactuals are judged more actionable than a post-hoc adverse-action-reason baseline. *(to be tested via rubric/user-study in Phase-2)*

## 2.5 Success Criteria (Phase-1)

Phase-1 succeeds when: schema locked; end-to-end pipeline runs from fresh checkout and emits a valid signed artifact; re-decisioning runtime with explicit escalation boundary works on the happy path; theorem stated with proof sketch; RBI §6 enforced in code; evaluation *designed* with harness scaffolding present. Phase-1 does **not** require the full evaluation *results* (those are Phase-1 Third Review / Phase-2 territory).

## 2.6 Evaluation Criteria

Latency (overhead p50/p95), soundness (agreement rate inside region = 100% by construction; escalation correctness outside), traceability (mapping coverage; derivation-tree completeness), recourse quality (actionability rubric), reproducibility (fresh-checkout demo < 5 min).

## 2.7 Deliverables

Locked schema; reference implementation (OSS); RBI §6 mapping-in-code; soundness theorem + proof sketch; evaluation harness; demo recording; Phase-1 report; review decks; arXiv preprint (Month 4).

---

# 3. Gap Analysis & Research-Gap Matrix

## 3.1 Per-work analysis

For each work: **Summary · Contribution · Limitation · Gap remaining · Why RegContest differs.**

**Sudjianto et al. 2026 — Scalable Runtime Governance for Agentic AI in Financial Services (Wells Fargo + Alan Turing).**
*Summary:* runtime governance framework (telemetry, authorisation, conformance, drift, containment). *Contribution:* strongest published bank-side agentic-AI governance. *Limitation:* entirely bank-internal; presumes explanations reach customers via existing grievance workflows. *Gap remaining:* no customer-facing artifact, no contestation mechanism. *Why RegContest differs:* RegContest is the customer-side artifact that snaps onto a Sudjianto-style governance layer; it does not compete, it completes.

**Wang et al. 2025 — MI9, Agentic Model Risk Management (Barclays MRM).**
*Summary:* six-component runtime safety framework (agency-risk index, FSM conformance, graded containment, telemetry, authorisation, drift). *Contribution:* operational MRM for agentic AI. *Limitation:* audit trail for the MRM officer, no contestability component. *Gap remaining:* customer has no structured handle. *Why RegContest differs:* RegContest adds the contestability primitive MI9 lacks.

**Mavračić 2025 — Policy Cards.**
*Summary:* machine-readable policy specs with NIST/ISO/EU-AI-Act crosswalks. *Contribution:* clean declarative policy format. *Limitation:* static; not bound to specific runtime decisions; silent on contestation. *Gap remaining:* no link from a declared policy to what actually fired in one decision. *Why RegContest differs:* a RegContest `bound_policy_clause` is the *runtime instantiation* of what a Policy Card *declares* — Policy Cards are conceptually upstream.

**Sudjianto et al. 2022 — Explaining Adverse Actions in Credit Decisions.**
*Summary:* regulatorily-compliant explanation of adverse credit actions. *Contribution:* intellectual ancestor of contestability-by-explanation. *Limitation:* explanation, not contestation; no re-decisioning, no soundness guarantee. *Gap remaining:* explanation ≠ a processable contest with an SLA. *Why RegContest differs:* RegContest turns the explanation into an actionable, re-decidable contract.

**CAS — Explainable AI Systems Must Be Contestable (arXiv:2506.01662).**
*Summary:* Contestability Assessment Score across 8 properties. *Contribution:* the leading *measurement* formalism for contestability. *Limitation:* post-hoc external rating; does not enact contestability inside the decision. *Gap remaining:* a high CAS score does not produce a contestable artifact at runtime. *Why RegContest differs:* by-construction enactment vs post-hoc scoring. **CAS is RegContest's natural baseline** (see §7).

**Toni et al. 2024 — Contestable AI Needs Computational Argumentation.**
*Summary:* argues contestability requires explicit (ABA-style) argumentation frameworks. *Contribution:* theoretical grounding. *Limitation:* general framework, not a banking-runtime mechanism; no policy binding or SLA. *Gap remaining:* no concrete regulated-finance instantiation. *Why RegContest differs:* the causal derivation tree is a *constrained, typed* argumentation structure specialised to regulated credit, narrow enough to admit a soundness proof.

**Toni et al. 2025 — Time Can Invalidate Algorithmic Recourse (FAccT).**
*Summary:* counterfactual recourse can expire under model/data drift. *Contribution:* names the temporal-validity problem. *Limitation:* diagnoses, does not provide a runtime artifact carrying validity. *Gap remaining:* no decision-time mechanism encoding validity horizons. *Why RegContest differs:* the `temporal_validity` field and (v2) policy-relevance drift detector operationalise this finding.

**Schmude et al. 2025 — user study on explanation use.**
*Summary:* users value actionable counterfactuals over feature attributions. *Contribution:* empirical justification for counterfactual-first design. *Limitation:* study, not a system. *Gap remaining:* none for RegContest's purpose — it is supporting evidence. *Why RegContest differs:* RegContest *builds* what this study says users want.

**GaaS — Gaurav et al. 2025 (Governance-as-a-Service, multi-agent).** *Summary:* governance layer for multi-agent systems. *Contribution:* service-oriented governance. *Limitation:* bank/operator-side; no artifact generation. *Gap remaining:* customer-side contestability. *Why RegContest differs:* artifact emission vs governance orchestration.

**AgentGov-SC — Butt et al. 2026 (smart cities).** *Summary:* agentic governance for smart cities. *Contribution:* shows the governance wave beyond finance. *Limitation:* procedural/post-hoc, not finance, not by-construction. *Gap remaining:* finance-specific, decision-time artifact. *Why RegContest differs:* domain + by-construction.

**Kao 2026 — Cryptographic Evidence; ZKMLOps.** *Summary:* cryptographic/ZKP primitives for verifiable AI evidence. *Contribution:* verifiability primitive. *Limitation:* complementary primitive, not a contestability mechanism. *Gap remaining:* what to make verifiable. *Why RegContest differs:* RegContest defines the *artifact* a Kao-style layer would later sign in zero-knowledge (v2).

## 3.2 Research-Gap Matrix

| Work | Domain | Side | Artifact at decision time? | Sound re-decision w/o model re-invoke? | Regulation-bound? | Key gap RegContest fills |
|---|---|---|---|---|---|---|
| Sudjianto 2026 | Fin services | Bank | No | No | Partial | Customer-side artifact |
| MI9 / Wang 2025 | Agentic AI | Bank | No | No | No | Contestability primitive |
| Policy Cards 2025 | AI gov | Both (static) | No | No | Crosswalk only | Runtime decision binding |
| Sudjianto 2022 | Credit | Customer (explain) | No | No | FCRA-aware | Contest + re-decision |
| CAS 2025 | Trustworthy AI | Customer | Score only | No | No | By-construction enactment |
| Toni 2024 | Trustworthy AI | Customer | No | No | No | Finance instantiation + proof |
| Toni 2025 | Trustworthy AI | Customer | No | No | No | Decision-time validity encoding |
| GaaS 2025 | Multi-agent | Bank | No | No | No | Artifact emission |
| AgentGov-SC 2026 | Smart cities | Both | Partial | No | No | Finance + by-construction |
| Kao 2026 / ZKMLOps | Regulated AI | Both | Crypto | No | No | The artifact to make verifiable |
| **RegContest** | **Reg. banking** | **Both** | **Yes** | **Yes (characterised region) + proven escalation** | **Yes (RBI §6 in code)** | — |

The last column of the bottom row is the thesis.

## 3.3 The de-circularisation move (most important paragraph in this document)

The literature gap is genuine, but the *defensibility* of "sound re-decision without model re-invocation" hinges on one move. Naively, a counterfactual is computed by querying M; replaying its stored answer is trivially "model-free." To make the claim non-trivial, define re-decisioning over a **region**, not over stored points:

- **Hard policy predicates** in credit are overwhelmingly **monotone thresholds** (e.g., FOIR ≤ 0.50, CIBIL ≥ 700, tenure ≥ 6 months). A contestation that moves an input *monotonically toward satisfaction* of a violated hard constraint has an analytically known effect on that predicate over an entire half-interval — no model query needed, for the whole region, not one point.
- **For the ML score component**, train the model with **monotonic constraints** on policy-relevant features (XGBoost supports per-feature monotone constraints natively). Then the *direction* of the score's response to those features is provably fixed, so re-decisioning over a monotone region of those features is sound *by the model's own structure*, again with no re-query.
- **Outside** the union of (monotone-policy region ∪ monotone-model region) — e.g., a contestation that changes a non-monotone or unconstrained feature — the runtime **must and does escalate**.

This converts a circular claim into two real theorems: (i) *soundness on the re-decidable region* and (ii) *completeness of escalation outside it*. It also yields a concrete, defensible architectural requirement (monotonic model training) that you can implement in an afternoon and that a reviewer will respect. **This is the spine of the research contribution.** Everything in §5 (Algorithm 6) and §9 (theorem) builds on it.

---

# 4. Novelty Assessment

## 4.1 What is genuinely novel (claimable as research)

1. **By-construction contestability artifact** that co-emits with the decision and is self-contained and regulation-bound — as a *runtime mechanism*, distinct from post-hoc scoring (CAS) or bank-side audit (Sudjianto/MI9).
2. **The re-decidable-region soundness/escalation framework** (§3.3, §9): a precise characterisation of when a model-free re-decision is provably correct, exploiting monotone policy predicates and a monotonicity-constrained model, with proven escalation outside the region.
3. **The typed causal derivation tree** as a *completeness-bearing* structure: a constrained computational-argumentation form for which input-completeness is checkable and on which the soundness proof rests.

## 4.2 What is engineering (claimable as contribution, not novelty)

- Integration of DiCE (counterfactuals), OPA/Rego (policy), Pydantic (schema), Ed25519 (signing) into one atomic emission path.
- The RBI §6 mapping-in-code with assembly-time enforcement (defensible *applied* contribution; novelty is in the *binding mechanism*, not the mapping content).
- The internal demonstration UI / MRM cockpit.

## 4.3 What is research vs engineering — the line to hold

Research = the theorem + the derivation-tree completeness property + the region characterisation. Engineering = everything that makes them runnable. In every review, *open* with the research and *use* the engineering as evidence that the research is real, not the other way round.

## 4.4 What should NOT be claimed

- ❌ A new XAI/counterfactual *technique* (you use DiCE).
- ❌ Operational cost reduction or 14→bounded-day improvement *as a result* (no bank deployment; it is motivation only).
- ❌ Regulatory *acceptance* (you demonstrate mechanical satisfiability, not regulator blessing).
- ❌ An *agentic* system in v1 (single model; agentic is motivation + v2).
- ❌ Cryptographic verifiability (v2; only "ZKP-amenable schema").
- ❌ Generalisation to EU/US regimes *as done* (parallel-regime mapping is future work).

## 4.5 Novelty Statement (thesis-ready)

> This work introduces *contestability by construction* for regulated banking AI: a decision-time, self-contained, regulation-bound artifact from which a re-decision can be computed without re-invoking the original model. Its core novelty is not the explanation components — which reuse established counterfactual and policy tooling — but (i) a formal characterisation of the *re-decidable region* over which a model-free re-decision is provably consistent with the full decision pipeline, obtained by exploiting the monotone structure of hard credit-policy predicates and a monotonicity-constrained scoring model, together with (ii) a proof that the runtime escalates, rather than emits an unsound decision, for any contestation outside that region. The artifact's typed causal derivation tree provides the input-completeness property on which this guarantee depends. The result occupies an empty cell in the current literature — by-construction, customer-side contestability for regulated credit — distinct from bank-side runtime governance (Sudjianto 2026; Wang 2025) and from post-hoc contestability measurement (CAS 2025; Toni 2024).

---

# 5. Architecture Design (v1)

## 5.1 Component responsibilities

1. **Decision Generation Service** — runs the monotonicity-constrained scoring model (XGBoost) + feature derivation; produces a raw score and the model-contribution vector. *Owns:* model inference, feature pipeline. *Boundary:* does not decide policy outcomes.
2. **Policy Engine** — evaluates the personal-loan policy bundle (OPA/Rego) over derived inputs; returns each bound clause with outcome, actual value, threshold, weight. *Owns:* hard/soft constraint evaluation, regulation references.
3. **Causal Derivation Engine** — assembles the typed derivation tree (feature → policy_check → model_score → decision) and asserts **input-completeness** (every input the model/policy used appears as a leaf). *Owns:* the structure the theorem operates on. *Boundary:* refuses to emit if completeness fails.
4. **Counterfactual Engine** — DiCE adapter over the monotonic model + policy constraints; produces minimal, actionable counterfactuals with actionability, temporal_validity, confidence. *Owns:* flip-condition generation.
5. **Evidence Mapper** — composes the pre-computed appeal path: maps submittable evidence types to the counterfactual(s) they satisfy, attaches per-option expected re-decision latency and the escalation SLA. *Owns:* evidence→counterfactual linkage.
6. **Contestability Artifact Generator (Assembler)** — gathers outputs of 1–5, enforces the RBI §6 mapping (refuses emission if any required clause field is empty/default), canonicalises and Ed25519-signs the artifact, writes to the Audit Store. *Owns:* atomic, regulation-gated emission.
7. **Re-Decisioning Runtime** — given a contestation against an artifact, computes the re-decidable region (§3.3), decides inside it deterministically (no model re-query), and **escalates** outside it. *Owns:* the soundness/escalation guarantee.
8. **Audit Store** — append-only / WORM-style persistence of artifacts and contestations (Postgres + content-addressing in v1; object-lock/WORM is a deployment note, not v1 code). *Owns:* §6.4 retention, reproducibility.
9. **Internal Demonstration UI (MRM Cockpit)** — engineering/MRM-facing view of decisions, artifacts, derivation trees, contestation replays, and §6 coverage. *Owns:* demonstrability; **not** a customer app (out of scope).

## 5.2 Data flow

```
Application inputs
   │
   ▼
[1 Decision Generation] ── model score + contributions ─┐
   │ derived features                                   │
   ▼                                                    ▼
[2 Policy Engine] ── bound clauses ──► [3 Causal Derivation] ──(completeness OK?)─┐
                                            │                                     │ no
                                            ▼                                     ▼
                              [4 Counterfactual Engine] (rejections)        REFUSE / manual
                                            │
                                            ▼
                                   [5 Evidence Mapper] ── appeal path
                                            │
                                            ▼
                              [6 Artifact Generator] ──(RBI §6 coverage OK?)── sign ──► [8 Audit Store]
                                            │ no → REFUSE                                   ▲
                                            ▼                                               │
                                        decision + artifact to caller                       │
                                                                                            │
Customer contestation ───────────────► [7 Re-Decisioning Runtime] ──(in region? decide : escalate)┘
```

## 5.3 APIs (illustrative, v1)

- `POST /v1/decide` → `{decision, artifact}` (artifact per schema v0.1).
- `GET /v1/artifacts/{decision_id}` → signed artifact (by `subject_ref` hash auth).
- `POST /v1/contest` `{decision_id, proposed_changes | evidence}` → `{re_decision | escalated, derivation_delta, latency_ms}`.
- `POST /v1/artifacts/{id}/verify` → signature + completeness + §6-coverage check.
- `GET /v1/compliance/coverage` → weekly §6 coverage report (catches checkbox-compliance).

## 5.4 Storage

Postgres for artifacts (JSONB), contestations, model/policy/manifest version registry. Content-addressed `decision_id`. Retention default 10 years (≥ §6.4's 5-year floor). WORM/object-lock noted for production; v1 enforces append-only at the application layer + DB constraints.

## 5.5 Security

Ed25519 artifact signing; PII minimisation (`subject_ref` = salted hash, never raw PII in the store); input-field handling deferred (encrypt/tokenise is a v0.2 open question — disclose it). AuthN on artifact retrieval via verified subject hash. Threat model documented (tamper detection via signature; replay via `issued_at` + content address).

## 5.6 Scalability

v1 is single-node and synchronous; the design is horizontally scalable because (a) decisioning is stateless given versioned model/policy bundles, (b) the Audit Store is append-only, (c) re-decisioning is read-only against a stored artifact. Scalability is *argued*, not load-tested at scale in Phase-1 (latency overhead is tested; throughput-at-scale is a v2 claim — do not overclaim).

---

# 6. Algorithm Design

Pseudocode is high-level and language-agnostic. All seven are Phase-1 designable; bold lines are where the soundness guarantee is enforced.

**Algorithm 1 — Decision Generation**
```
function decide(app_inputs, manifest):
    x ← derive_features(app_inputs, manifest.feature_spec)
    policy ← PolicyEngine.evaluate(x, manifest.policy_bundle)   # bound clauses
    score, contribs ← Model.predict(x)            # monotonicity-constrained model
    if any(c.weight == HARD and c.outcome == VIOLATED for c in policy):
        decision ← REJECTED
    else:
        decision ← threshold_decision(score, manifest.score_cutoffs)  # approved/manual/rejected
    return decision, x, policy, score, contribs
```

**Algorithm 2 — Artifact Generation (Assembler)**
```
function generate_artifact(decision, x, policy, score, contribs, manifest):
    tree ← CausalDerivation.build(x, policy, score, contribs)
    assert tree.is_input_complete()                  # else REFUSE (manual_review)
    cfs ← (decision == REJECTED) ? Counterfactual.generate(x, policy, Model) : []
    appeal ← (decision == REJECTED) ? EvidenceMapper.compose(cfs, manifest) : null
    reg_map ← map_regulation(policy, appeal, manifest.regulation)   # RBI §6
    assert reg_map.all_required_clauses_satisfied()  # HARD CHECK; else REFUSE
    artifact ← assemble(decision, x, policy, cfs, appeal, tree, reg_map, versions)
    artifact.signature ← Ed25519.sign(canonical_json(artifact))
    AuditStore.append(artifact)
    return artifact
```

**Algorithm 3 — Counterfactual Construction**
```
function generate(x, policy, Model):
    targets ← violated_hard_clauses(policy) ∪ near_miss_soft(policy)
    raw ← DiCE.diverse_counterfactuals(x, Model, desired=APPROVED, k=K,
                                       features_to_vary=actionable_features,
                                       monotone_constraints=policy.monotone_dirs)
    cfs ← []
    for r in raw:
        minimise(r)                                  # smallest change set
        cfs.add({changes, predicted=APPROVED,
                 actionability=score_actionability(r),
                 temporal_validity=validity_horizon(r, drift_profile),
                 confidence=Model.margin_confidence(r)})
    return dedupe_dominated(cfs)
```

**Algorithm 4 — Evidence Mapping**
```
function compose(cfs, manifest):
    options ← []
    for ev in manifest.evidence_catalog:           # e.g. salary_slip, emi_closure_letter
        satisfied ← [cf.id for cf in cfs if ev.affects ⊇ cf.changed_features]
        if satisfied: options.add({ev.type, would_satisfy=satisfied,
                                    expected_latency=ev.proc_cost})
    return {options, escalation="manual_review_after_2_failures",
            escalation_sla_hours=manifest.sla}
```

**Algorithm 5 — Contest Submission**
```
function submit_contest(decision_id, payload):
    A ← AuditStore.get(decision_id)
    assert Ed25519.verify(A)                         # tamper check
    if payload is evidence_type:
        changes ← resolve_evidence_to_changes(payload, A.appeal_path)
    else:
        changes ← payload.proposed_changes
    return RedecisionRuntime.redecide(A, changes)
```

**Algorithm 6 — Re-Decisioning Runtime (the guarantee)**
```
function redecide(A, changes):
    x' ← apply(A.inputs, changes)
    # 1. Is x' inside the re-decidable region of A?
    for f in changes.features:
        if f not in A.monotone_features: return ESCALATE("non-monotone feature")
        if direction(changes[f]) ≠ A.monotone_dir[f]: return ESCALATE("adverse direction")
    # 2. Policy side: recompute hard clauses analytically over monotone predicates
    policy' ← reevaluate_monotone(A.bound_policy_clauses, x')
    if any(c.weight==HARD and c.outcome==VIOLATED for c in policy'):
        return DECISION(REJECTED, derivation_delta(A, x', policy'))   # still blocked, sound
    # 3. Model side: monotone model ⇒ score moves in known direction; check it clears cutoff
    if monotone_score_clears_cutoff(A, x'):                            # provable, no re-query
        return DECISION(APPROVED, derivation_delta(A, x', policy'))
    else:
        return ESCALATE("clears policy but model margin unproven")     # conservative, sound
```
*Soundness rests on lines 1–3: every auto-decision is over a region where the outcome is analytically determined by monotonicity; every other case escalates.*

**Algorithm 7 — Artifact Validation**
```
function validate(A):
    return Ed25519.verify(A)
       and A.causal_derivation.is_input_complete()
       and regulation_coverage(A, RBI_DL_6).all_satisfied()
       and schema_conformant(A, version=A.artifact_version)
```

---

# 7. Dataset Strategy

## 7.1 The honest constraint

No public dataset captures Indian retail-credit semantics (CIBIL, FOIR, employment tenure, EMI burden, joint applications) with the policy-relevant features RegContest reasons over. Using Lending Club / US data would make counterfactuals domain-invalid — a reviewer (especially an Indian academic) will catch this (Premortem #3).

## 7.2 Recommended two-track strategy

**Track A (primary) — Synthetic Indian-realistic dataset (~10k applications).** A *disclosed generative process*, not fabricated results. Document: feature list, marginal distributions anchored to public aggregate statistics (RBI/CIBIL/industry reports for income bands, score distributions, default rates), a transparent labelling function for default, and injected realistic correlations (income↔FOIR, tenure↔stability). **State clearly:** synthetic data is a *methodology*; metrics computed on it are *real results on synthetic data*, never presented as production performance. This is standard and accepted in FAccT/ICAIF-style work when disclosed.

**Track B (external validity) — a real public dataset** to validate that the *modelling and counterfactual methodology* behaves sanely: **German Credit (Statlog, UCI)** (small, classic, interpretable) and/or **Home Credit Default Risk (Kaggle)** (large, bureau-style features). Use Track B to show the pipeline isn't synthetic-data-overfit; do not use it for Indian-context counterfactual claims.

## 7.3 Feature set (policy-relevant, monotone-tagged)

| Feature | Type | Monotone dir (toward approval) | Policy use |
|---|---|---|---|
| monthly_income (documented) | num | ↑ | FOIR, eligibility |
| existing_emi_monthly | num | ↓ | FOIR |
| requested_emi | num | ↓ | FOIR |
| FOIR (derived) | num | ↓ | hard clause ≤ 0.50 |
| CIBIL_score | num | ↑ | hard clause ≥ threshold |
| employment_tenure_months | num | ↑ | stability clause |
| age | num | (banded) | eligibility |
| loan_amount, tenure | num | context | affordability |
| employment_type, residence_type | cat | — | policy modifiers |

Monotone tags drive both the model's monotone constraints and the re-decidable region (§3.3).

## 7.4 Limitations & suitability

Synthetic data cannot establish real-world predictive performance or fairness across true subpopulations — and you will not claim it does. It is *suitable* for: overhead measurement, soundness/escalation testing, derivation-tree completeness, §6 coverage, and counterfactual *actionability* assessment in a controlled, domain-faithful setting. Fairness/bias auditing of the synthetic generator's assumptions is itself a disclosed limitation and a Phase-2/future-work item.

---

# 8. Experimental Design (designed now; executed in Phase-1 Third Review / Phase-2)

No results exist. The following are *protocols* with *target* values, to be filled with observed values later. Each is labelled by the RQ/hypothesis it tests.

| Exp | Tests | Protocol | Metric | Target (hypothesis, not result) | Baseline |
|---|---|---|---|---|---|
| E1 Overhead | RQ1/H1 | Run N=10k decisions; measure model-only vs model+artifact wall time | p50/p95 added latency | < 100 ms p95 overhead | model-only inference |
| E2 Contest latency | RQ1 | Submit M contestations; measure re-decision time | p95 re-decision latency | < 1 s (no model re-query) | full-pipeline re-run |
| E3 Soundness | RQ2/H2 | For all contestations *inside* region, compare runtime re-decision vs full-pipeline re-run | agreement rate | 100% by construction | full re-run = ground truth |
| E4 Escalation completeness | RQ2/H2 | For contestations *outside* region (random non-monotone perturbations), check runtime escalates | unsound-auto-decision rate | 0% | full re-run |
| E5 Traceability | RQ3/H3 | For all artifacts, check §6 clause→field coverage + derivation completeness | coverage % | 100% | — |
| E6 Recourse quality | RQ4/H4 | Rubric (actionability, specificity, domain-validity) on artifact CFs vs post-hoc adverse-action text | rubric score / preference | CF preferred | post-hoc adverse-action notice + CAS-style scoring |
| E7 Explainability usefulness | RQ4 | (Phase-2) small user study or expert panel rating derivation-tree clarity | Likert | — | feature-attribution baseline |

**Soundness experiment design note (critical):** E3's "100% by construction" is only meaningful *with* E4. Report them together: inside-region agreement *and* outside-region escalation. A 100% inside-region agreement alone is the circularity trap; the pair is the real evidence. The *full-pipeline re-run* (actually re-invoking M) is the ground-truth oracle against which the model-free runtime is checked — this is how you empirically defend the theorem.

Statistical hygiene: report distributions not just means; fix seeds; pin library versions; publish the harness. No cherry-picking; pre-register the metric definitions in the report.

---

# 9. Formal Contribution (Theorem)

## 9.1 Definitions

- Decision pipeline `Π = (P, M, g)`: policy evaluation `P`, monotonicity-constrained model `M`, decision rule `g` combining hard-constraint outcomes and `M`'s score against cutoffs. `Π(x) ∈ {approved, rejected, manual_review}`.
- Artifact `A = generate(x)` carries: inputs `x`, bound clauses with thresholds/directions, model contributions, derivation tree `T`, and the per-feature monotone direction map `μ`.
- **Monotone feature set** `F_μ`: features on which both the relevant hard policy predicates and `M` are monotone (by construction: policy thresholds are monotone; `M` trained with monotone constraints on `F_μ`).
- **Re-decidable region** `R(A) = { x' : x' differs from x only on features in F_μ, each in the approval direction μ }`.

## 9.2 Assumptions

(A1) Derivation-tree completeness: every input `P` and `M` depend on appears in `T`. (A2) Hard policy predicates over `F_μ` are monotone threshold predicates. (A3) `M` is monotone on `F_μ` in directions `μ` (enforced at training; *verified* on a held-out grid). (A4) `g` is monotone in `M`'s score and in hard-constraint satisfaction. (A5) The contestation is expressed as changes to inputs (evidence resolves to input changes via the appeal path).

## 9.3 Formal statements

**Theorem 1 (Soundness on the re-decidable region).** For every contestation yielding `x' ∈ R(A)`, the Re-Decisioning Runtime returns `D' = Π(x')`, without invoking `M`.
*Proof sketch.* By A2, each violated hard predicate's truth on `x'` is determined by comparing the moved input to its stored threshold along `μ` — computable from `A` alone. If any hard predicate is still violated, A4 gives `Π(x') = rejected`, which the runtime returns (Alg 6 step 2). Otherwise, by A3 and A4, moving `F_μ` features in direction `μ` cannot decrease `M`'s score nor flip `g` adversely; if the stored score plus the guaranteed-monotone improvement provably clears the cutoff, `Π(x') = approved`, returned without re-query (Alg 6 step 3). All quantities used are in `A`. ∎(sketch)

**Theorem 2 (Completeness of escalation).** For every contestation with `x' ∉ R(A)`, the runtime escalates; it never emits an auto-decision unsupported by Theorems 1's conditions.
*Proof sketch.* Alg 6 step 1 rejects any change touching a feature outside `F_μ` or moving in an adverse direction; step 3 escalates when monotonicity does not *provably* clear the cutoff. Hence any non-escalated case satisfies Theorem 1's premises. ∎(sketch)

**Corollary (No unsound auto-decision).** The runtime's auto-decisions are a subset of `Π`'s decisions on `R(A)`; outside `R(A)` it abstains. This is the property E3+E4 test empirically.

## 9.4 Limitations of the formalism (state these — they earn credibility)

- Soundness is **conditional on A1–A4**; if monotone training is skipped, Theorem 1 weakens to the trivial stored-point claim (the circularity). Hence monotone training is not optional — it is what makes the theorem real.
- The region `R(A)` is a *subset* of all valid contestations; many real contestations escalate. This is *intended* (conservative soundness) but bounds the "common-case acceleration" claim — quantify the escalation rate in E4, do not assume it is small.
- A3 is enforced approximately (training constraint + grid verification), not symbolically proven for arbitrary `M`; disclose the verification method and its coverage.
- Manual-review decisions and soft-constraint weighted scores are handled conservatively (escalate) in v1; full treatment is future work.

---

# 10. Complete Phase-1 Report (submission-ready draft)

> Formatting note: this is original prose for a Turnitin-checked report. Citations use author-year; populate the reference list (§10.18) into your department's style. Do not paste from source papers; the summaries here are paraphrased analysis.

### 10.1 Project Title
**RegContest: Contestability-by-Construction for Regulated Banking AI — A Decision-Time Artifact with Provably Sound, Model-Free Re-Decisioning.**
*(Working title; the brief flags a Week-4 name review. Alternatives: "RegContest: A Runtime Recourse Artifact for Indian Retail Credit Decisions.")*

### 10.2 Abstract
Banking AI decisions are contestable in law but not in mechanism. When an AI rejects a personal-loan application, the customer enters a slow, manual grievance loop in which even the bank cannot readily reconstruct why the model decided as it did. Regulations — RBI Digital Lending Guidelines §6, EU AI Act Art. 86, US FCRA — mandate contestability, yet no published technical pattern enacts it efficiently at runtime. This work proposes RegContest, a framework in which every decision co-emits a self-contained, machine-verifiable *contestability artifact* comprising minimal counterfactual flip-conditions, the bound policy clauses (traced to regulation), a pre-computed appeal path with SLAs, and a typed causal derivation tree. The central contribution is a *re-decisioning runtime* that computes a customer's re-decision from the artifact alone — without re-invoking the original model — and a formal result characterising the *re-decidable region* over which this re-decision is provably consistent with the full decision pipeline, with provable escalation outside that region. Soundness is obtained by exploiting the monotone structure of hard credit-policy predicates and a monotonicity-constrained scoring model. Phase-1 delivers the locked artifact schema, an end-to-end reference implementation for Indian retail personal-loan adjudication, an RBI §6 mapping enforced in code, the soundness theorem with proof sketch, and an evaluation design. *(No results are reported in Phase-1; targets are stated as hypotheses.)*

### 10.3 Introduction
Adverse credit decisions are among the highest-stakes automated decisions a consumer encounters. As banks move from single scorecards toward complex and increasingly agentic decisioning, the post-hoc grievance workflow becomes both costlier and less informative: there is no single artifact a front-line agent or the customer can inspect to learn what would have changed the outcome. The regulatory response (RBI, EU, US) asserts a *right* to contest but specifies no *mechanism*. The research community has, separately, built strong bank-side runtime governance and strong post-hoc contestability *measurement* — but not a runtime mechanism that *enacts* customer-side contestability at decision time. RegContest addresses precisely this gap.

### 10.4 Problem Statement
There is no published technical pattern that, at decision time in regulated retail credit, emits a self-contained structure enabling a customer to contest a decision and obtain a *correct* re-decision in bounded time without re-running the original model. The research problem is the *constructibility and soundness* of such a structure; the operational cost of the grievance loop is the motivation, not a claimed outcome.

### 10.5 Objectives
(O1–O6 as in §2.3.)

### 10.6 Scope
**In scope (v1):** one use case (personal loan, Indian retail), one regulation end-to-end (RBI DL §6), artifact schema v0.1, end-to-end runtime, re-decisioning with characterised soundness, RBI §6 enforced in code, evaluation design + harness, OSS reference implementation, internal MRM demonstration UI, a second *stub* manifest (Card-Limit-Change) to show the abstraction. **Out of scope (v2+):** multiple live use cases, multi-agent flows, policy-relevance drift detection, cryptographic/ZKP verifiability, real bank integration, customer-facing app, cross-regime (EU/US) mappings.

### 10.7 Literature Survey
*(Synthesised from §3; in the report, expand each into a paragraph of original prose. Group as: bank-side runtime governance — Sudjianto 2026, Wang 2025, Gaurav 2025; policy specification — Mavračić 2025; adverse-action explanation — Sudjianto 2022; contestability theory & measurement — CAS 2025, Toni 2024, Toni 2025, Schmude 2025; adjacent governance — Butt 2026, IBM AGENTSAFE, Murugesan 2025, Kurshan et al.; verifiability futures — Kao 2026, ZKMLOps.)*

### 10.8 Research Gap Analysis
*(The matrix in §3.2 + the de-circularisation argument in §3.3.)* The literature divides into bank-side governance (audit for the bank) and post-hoc contestability (scoring/argumentation for assessment). The intersection — by-construction, customer-side, regulation-bound, soundly re-decidable contestability for retail credit — is empty. RegContest fills it; the soundness theorem is what makes "filling it" a research result rather than an engineering integration.

### 10.9 Existing System Analysis
Today's flow: AI rejects → generic SMS → call centre (agent lacks the reason) → written grievance → manual review (~14 days) → outcome with little learning for either side. Limitations: opacity (no structured reason at decision time), latency (manual loop), non-actionability (no concrete flip-conditions), non-reproducibility (no signed, versioned record), and weak regulatory traceability (compliance asserted, not mechanically enforced).

### 10.10 Proposed System
RegContest co-emits a signed contestability artifact with every decision and serves re-decisions from that artifact via a runtime with a proven soundness/escalation boundary. *(Narrative of §5.1–5.2.)*

### 10.11 Architectural Design
*(Insert the §5 component list, the data-flow diagram, the `design/architecture/RegContest_Architecture.*` figure, APIs, storage, security, scalability.)*

### 10.12 Component Design
*(Per-component responsibilities, inputs/outputs, and boundaries from §5.1; one subsection per component, each with its interface contract.)*

### 10.13 Data Flow Design
*(The §5.2 diagram with a step-by-step narrative; emphasise the two refusal gates — derivation-completeness and §6-coverage — as first-class control flow.)*

### 10.14 Module Design
Modules: `schema/` (Pydantic models), `decision/` (model + features), `policy/` (Rego bundles + evaluator), `derivation/` (tree builder + completeness check), `counterfactual/` (DiCE adapter), `evidence/` (appeal-path composer), `assembler/` (signing + §6 gate), `redecision/` (runtime), `store/` (audit persistence), `ui/` (cockpit), `eval/` (harness).

### 10.15 Algorithm Design
*(The seven algorithms in §6, with Algorithm 6 (re-decisioning) and the completeness check in Algorithm 2 highlighted as the research-bearing routines.)*

### 10.16 Expected Outcomes
A locked schema; a reproducible end-to-end demo (decision → artifact → contestation → re-decision/escalation); the soundness theorem with proof sketch; RBI §6 enforced in code with 100%-coverage assertion; an evaluation harness ready to produce E1–E6; an arXiv preprint establishing priority. *(All quantitative figures are targets/hypotheses, not results.)*

### 10.17 Project Timeline (Phase-1, aligned to PES reviews)
| PES milestone | Weeks | Deliverables |
|---|---|---|
| **Zeroth Review** (done) | — | Title/abstract, intro, lit survey, proposed system, timeline, refs |
| Foundation | 1–4 | Reading complete; related-work table; RBI §6 clause chosen; schema v0.1 **locked**; architecture v0.1; paper outline; **Phase-1 gate** |
| **First Review** | ~5–6 | Title/abstract, **architectural design**, algorithms/techniques, expected outcomes, refs; *(GL rubric lists "30% code" — see §11.1 for how to satisfy this honestly)* |
| Build core | 5–12 | Synthetic dataset; monotone XGBoost; schema in Pydantic; DiCE adapter; Rego bundle; derivation tree; appeal-path composer; re-decisioning runtime; end-to-end ≤ target latency; §6 wired |
| **Second Review** | ~13–14 | Detailed algo design, candidate contribution, intermediate results, refs; "80% code" |
| Evaluate + write | 13–20 | E1–E6 executed; soundness eval (inside+outside region); CAS baseline; **arXiv preprint (Month 4)**; full draft |
| **Third Review** | ~19–20 | Overall design, experimental results, performance evaluation, model comparison, refs; "100% code + demo"; **journal/workshop draft** |
| Phase-1 ESA | post-internal | ESA PPT (Olympus template) + code walkthrough/demo |

### 10.18 References
*(All verified per `paper/references/related_work.md`. Final report uses department citation style.)*
1. Sudjianto et al. (2026). *Scalable Runtime Governance for Agentic AI in Financial Services.* SSRN 6567199.
2. Wang et al. (2025). *MI9 — Agentic Model Risk Management.* arXiv:2508.03858.
3. Mavračić (2025). *Policy Cards.* arXiv:2510.24383.
4. Sudjianto et al. (2022). *Explaining Adverse Actions in Credit Decisions.* arXiv:2204.12365.
5. *Explainable AI Systems Must Be Contestable (CAS).* arXiv:2506.01662.
6. Toni et al. (2024). *Contestable AI Needs Computational Argumentation.* arXiv:2405.10729.
7. Toni et al. (2025). *Time Can Invalidate Algorithmic Recourse.* ACM FAccT, 10.1145/3715275.3732008.
8. Schmude et al. (2025). arXiv:2504.18236.
9. Gaurav et al. (2025). *Governance-as-a-Service (GaaS).*
10. Butt et al. (2026). *AgentGov-SC.* arXiv:2605.01091.
11. IBM. *AGENTSAFE.* arXiv:2512.03180.
12. Murugesan (2025). IEEE Intelligent Systems, 10.1109/MIS.2025.3544940.
13. Kurshan, Balch, Byrd. arXiv:2512.11933.
14. Kao (2026). *Cryptographic Evidence.* arXiv:2511.17118.
15. *ZKMLOps.* arXiv:2510.26576.
16. Mothilal, Sharma, Tan (2020). *DiCE: Diverse Counterfactual Explanations.* ACM FAT*.
17. Wachter, Mittelstadt, Russell (2017). *Counterfactual Explanations.* Harvard JOLT.
18. Ustun, Spangher, Liu (2019). *Actionable Recourse in Linear Classification.* ACM FAT*.
19. Open Policy Agent / Rego documentation.
20. Reserve Bank of India. *Guidelines on Digital Lending*, Sep 2022 (upd. 2024-25), §6.
21. European Parliament & Council. *Regulation (EU) 2024/1689 (AI Act)*, Arts. 14, 86.
22. Federal Reserve/OCC/FDIC. *SR 26-2 Interagency Guidance on MRM*, Apr 2026.
23. 15 U.S.C. §1681 et seq. *Fair Credit Reporting Act.*

---

# 11. Reviewer Simulation

For each reviewer: strengths, weaknesses, risks, critical questions, approval probability. Read the questions aloud and make sure you can answer each in under a minute.

## 11.1 PES Faculty Reviewer (academic rigour, process-compliance)
**Strengths:** clear problem, formal contribution present, mature planning artifacts, regulation grounding. **Weaknesses:** research-vs-engineering line must be explicit; the GL Phase-1 rubric expects "base-paper replication" and "30% code at First Review," but RegContest is a synthesis with *no implementation yet*. **Risks:** (a) being marked down for no code at First Review; (b) "is the artifact a research contribution?" **Critical questions:** *What is your single base paper?* *Where is your 30% implementation?* *Is this not just integration?* **How to answer (a)/(b):** Designate **CAS (2025)** and **Sudjianto (2026)** as the twin base works; frame Phase-1 replication as reproducing a CAS-style contestability assessment and a Sudjianto-style governance telemetry as **baselines**, against which RegContest's by-construction artifact is the measured delta — this satisfies "replicate then improve." For "30% code," front-load Weeks 5–6 so that by First Review you have: schema in Pydantic + a working `POST /decide` emitting an artifact on the synthetic dataset (a genuine ~30% slice). Lead every review with the theorem. **Approval probability: 80–85%** (conditional on having *some* runnable slice by First Review).

## 11.2 Great Learning Reviewer (deliverable cadence, demo-ability)
**Strengths:** gated plan, OSS + demo orientation, clear milestones mapped to reviews. **Weaknesses:** ambitious for 25 h/wk + full-time; two-manifest temptation. **Risks:** slipping the code cadence (30/80/100%); demo not runnable from fresh checkout. **Critical questions:** *Can you demo end-to-end from a clean clone?* *Is the second manifest real or stubbed?* *Is the preprint on track?* **How to answer:** `make demo` by Week 8; Card-Limit manifest is *explicitly* a stub; arXiv at Month 4 is a hard gate. **Approval probability: 80%.**

## 11.3 Banking Domain Expert (realism, regulatory fidelity)
**Strengths:** correct use of FOIR/CIBIL/tenure; RBI §6 mapped concretely; Indian-context dataset; honest "not a replacement for grievance officers." **Weaknesses:** synthetic data; joint-application handling deferred; soft-constraint scoring conservative. **Risks:** "your counterfactuals are not actionable in practice (e.g., 'increase income' is not actionable)." **Critical questions:** *Are your flip-conditions things a real customer can act on?* *Does §6.4 retention/WORM actually hold?* *How do you handle joint applications and re-applications?* **How to answer:** actionability scoring + an actionable-features whitelist (e.g., close an existing EMI, document additional income, reduce requested amount/tenure) rather than "earn more"; retention enforced at store layer; joint-applications disclosed as v0.2. **Approval probability: 75–80%.**

## 11.4 AI Governance Researcher (novelty, formalism, positioning)
**Strengths:** genuine empty cell in the matrix; a real theorem; engages CAS/Toni precisely. **Weaknesses:** the circularity trap; the "agentic" overreach; soundness assumptions (monotonicity) constrain generality. **Risks:** *the* existential question — "isn't your soundness trivial?" **Critical questions:** *Is your soundness theorem more than replaying a stored counterfactual?* *Where is the agency?* *How large is the re-decidable region in practice (escalation rate)?* *How do you verify model monotonicity?* **How to answer:** the §3.3 / §9 region framework (monotone policy + monotone model ⇒ region soundness + escalation completeness); drop agentic claims to "infrastructure for"; report the escalation rate honestly (E4); disclose grid-verification of monotonicity. **Approval probability: 70–80%** (the most demanding reviewer; the theorem sharpening is what moves this from 60% to 80%).

## 11.5 Aggregate
With the theorem de-circularised, agentic framing made honest, and a runnable ~30% slice by First Review, **aggregate Phase-1 approval probability ≈ 80%.** Without the theorem fix, it drops toward 55–60% (engineering-not-research risk + circularity).

---

# 12. Approval Readiness Assessment

## 12.1 Readiness scorecard (Phase-1)

| Criterion | Status | Gap to close |
|---|---|---|
| Problem clarity | ✅ Strong | Separate problem (constructibility) from motivation (cost) |
| Novelty | 🟡 Conditional | De-circularise theorem (§3.3); make agentic framing honest |
| Formal contribution | 🟡 Drafted | Add monotone-model assumption; write proof sketch (Week 8) |
| Research vs engineering | 🟡 | Lead with theorem in every review |
| Architecture | ✅ Designed | Wire §6 enforcement + completeness gate as code, not docs |
| Algorithms | ✅ Designed | Implement Alg 6 with explicit escalation |
| Dataset | 🟡 Strategy set | Build synthetic set Week 2; add German/Home-Credit validity check |
| Evaluation | ✅ Designed (E1–E7) | Pair E3 with E4 always; pre-register metrics |
| Regulatory mapping | ✅ In repo | Keep enforced in code (Premortem #6) |
| Code at First Review (GL) | 🔴 Not started | Front-load Weeks 5–6: schema + `/decide` slice = honest 30% |
| Reproducibility | 🟡 | `make demo` by Week 8 |
| Priority/scoop risk | 🟡 | arXiv preprint Month 4 (hard gate) |

## 12.2 The three things that most move approval probability
1. **De-circularise the soundness theorem** (monotone policy + monotone model → region soundness + escalation completeness). Highest leverage; converts the project from "good engineering" to "defensible research."
2. **Have a runnable ~30% slice by First Review** (schema + `/decide` emitting a signed artifact on synthetic data) so the GL rubric's "30% code" is met honestly and the demo story starts early.
3. **Make the agentic framing honest** ("contestability infrastructure that agentic decisioning will require," demonstrated on a single model) — removes the easiest reviewer kill-shot.

## 12.3 Top risks → mitigations (carried from premortem, prioritised for approval)
- Circularity of soundness → §3.3/§9 region framework. **(Do first.)**
- "Engineering, not research" → lead with theorem; novelty table §4.
- No code at First Review → front-load Weeks 5–6.
- Synthetic-data dismissal → disclose generative process + external-validity track.
- Scoop → arXiv Month 4.
- Scope overrun → cut second manifest to stub; cut ZKP entirely.

## 12.4 Bottom line
This is an approvable Phase-1 with a genuine research gap and a real (if currently under-specified) formal contribution. The single highest-value action is sharpening the soundness theorem so it is both **true** and **non-trivial**; the single highest-risk process item is arriving at the GL First Review with **zero runnable code**. Address those two and Phase-1 approval probability sits around **80%**.

---

## Appendix A — Note on academic integrity
All prose here is original analysis written for this project; literature summaries are paraphrased, not copied, and every citation traces to a source verified in `paper/references/related_work.md`. No experimental result, dataset statistic, or model metric in this document is real — quantitative figures are explicitly labelled targets/hypotheses. Synthetic data, where recommended, is a disclosed experimental methodology, not fabricated evidence. This separation is what keeps the eventual report defensible under Turnitin and viva scrutiny.
