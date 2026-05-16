# 24-Week Build Plan

This is the working plan for RegContest, designed for ~25 hours/week of effort alongside a full-time job. It is structured as four phases, each ending in a hard gate where you decide whether to proceed, refactor, or pivot.

The cardinal rule: **gates are not negotiable**. If you fail to clear a gate, you either scope down or extend the phase by up to two weeks. You do not pretend the gate passed.

---

## Phase 1 — Foundation (Weeks 1–4)

**Gate question:** *Is the contribution real?*

A failure here looks like: "I've been reading for a month and I still cannot articulate in one sentence what is novel about my work."

### Week 1 — Reading
- Read in this order: Sudjianto 2026, CAS, MI9, Policy Cards, AgentGov-SC, Toni 2024, Mavračić 2025, Kao 2026, ZKMLOps.
- One paragraph per paper, capturing what it does and what it does not do that RegContest does.
- Save each paragraph in `paper/references/notes_<author>_<year>.md`.

### Week 2 — Positioning
- Build the related-work table (single file, single source of truth).
- Write the regulatory-anchor paragraph (RBI §6 + EU AI Act Articles 14 and 86 + SR 26-2).
- Identify the one regulation clause the system will enforce end-to-end.

### Week 3 — Sketches
- Schema v0.1 written in markdown with example JSON.
- Policy DSL — sketch the grammar; pick OPA/Rego or a custom DSL with reasons.
- Architecture v0.1 — the seven-layer diagram (already drafted; refine).

### Week 4 — Paper outline
- Section-by-section paper outline (intro, related work, system, evaluation, discussion).
- Abstract draft.
- Show to guide. **Phase 1 gate decision: proceed, refactor, or pivot.**

---

## Phase 2 — Build Core (Weeks 5–12)

**Gate question:** *Does the system work?*

A failure here looks like: "I have lots of code, but I cannot run the end-to-end demo from a fresh checkout in under five minutes."

### Weeks 5–6 — Foundation
- Repo set up cleanly (this is what we just did).
- Synthetic Indian-realistic credit dataset (~10k applications).
- Underlying ML model — XGBoost on the synthetic data, with the policy-relevant features clearly callable.

### Weeks 7–8 — Schema and primitives
- Schema v1 implemented in Python (Pydantic models).
- Counterfactual generation working (DiCE adapter for XGBoost).
- Policy DSL implemented on OPA/Rego with the personal-loan bundle.

### Weeks 9–10 — Core decisioning
- Causal derivation tree builder.
- Appeal path composer (pre-computes evidence options).
- Re-decisioning runtime (deterministic, no model re-query).

### Week 11 — Integration and latency
- End-to-end happy path under 250ms p95.
- RegContest overhead alone under 100ms p95.
- RBI §6 mapping fully wired (each clause linked to artifact field).

### Week 12 — Demo
- Demo recording of end-to-end flow (decision → artifact → contestation → re-decision).
- Soundness statement formally written.
- **Phase 2 gate decision.**

---

## Phase 3 — Evaluate and Write (Weeks 13–20)

**Gate question:** *Is it publishable?*

A failure here looks like: "I have a paper draft but it doesn't say anything beyond what I described in Week 4."

### Weeks 13–14 — Evaluation
- Latency evaluation under load.
- Soundness evaluation: cases where re-decisioning agrees and disagrees with full model re-query.
- Comparison against baseline (post-hoc CAS scoring).

### Week 15 — arXiv priority preprint
- Short version (4–6 pages) posted to arXiv. **This is the priority claim**. Date matters more than completeness.

### Weeks 16–17 — Full paper
- Full paper draft.
- Internal review (guide + one external reader).

### Week 18 — Revision
- Address review comments.
- Add experiments suggested by reviewers if feasible.

### Week 19 — Submission and OSS launch
- Submit to workshop track (FAccT, AIES, or ICAIF).
- Open-source the implementation. README must let a stranger run the demo in 5 minutes.

### Week 20 — **Phase 3 gate decision.**

---

## Phase 4 — Viva and Consolidation (Weeks 21–24)

### Week 21 — Slide deck for viva.
### Week 22 — Mock viva with guide.
### Week 23 — Optional: provisional patent filing.
### Week 24 — M.Tech viva.

---

## Effort budget

25 hours/week × 24 weeks = 600 hours. A 2-week buffer is built in (Diwali, work crunches, illness, mid-course refactor).

If consistent effort is below 15 hours/week by Week 3, **shift the entire plan by one month rather than abandoning a phase**. Telescoping phases is how research projects die.

## Decision rules

- **Schema instability after Week 4.** Lock the schema. Changes after Week 4 are v2 problems.
- **Tool choice paralysis.** Default to the most boring choice (Postgres, FastAPI, OPA, Pydantic). Novelty is in the contribution, not the stack.
- **Scope creep.** Anything not on the M.Tech vertical slice from the project brief is a v2 problem. Write it down. Do not build it.
- **Premortem mitigation.** Once a week (Sunday), re-read `planning/premortem.md` and check whether any failure mode is materialising.
