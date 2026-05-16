# Premortem — How RegContest Could Fail

> *It's October 2026. M.Tech viva is in three weeks. The project is mediocre. Why?*

A premortem written before the work starts is the cheapest way to surface failure modes that would otherwise emerge only after they have done damage. This document lists the ten most likely ways this project could end up mediocre or worse, with a mitigation for each.

Re-read this once a week. If any failure mode is materialising, address it that week, not next month.

---

## 1. Schema instability (highest likelihood)

**Failure mode.** The contestability artifact schema gets redesigned four times. By Month 5 you have the prettiest schema in the world and no working runtime. Reviewers smell unsettledness in the paper.

**Mitigation.** Lock the schema at the end of Week 4 by committing `design/schemas/contestability_artifact_v0_1.md` with an explicit `## Status: locked for v1` line. Any change after Week 4 requires a v0.2 schema, kept separate. The v0.1 implementation does not change.

---

## 2. The agentic part collapses into "LLM with prompts"

**Failure mode.** Reviewer asks: "Where is the agency in your agentic system?" You: "Well, it calls tools and reasons in steps and..." Reviewer: "So a chatbot with function calls." Game over.

**Mitigation.** Pick one specific agentic property the system must demonstrate (planning, multi-step reasoning with rollback, tool selection from a wide set, etc.). Make that property visible in the architecture and the demo. If the system can't show it, you don't have an agent yet — say so, and frame the work as a *preparation for* agentic systems instead.

---

## 3. Dataset gets dismissed early and revenges later

**Failure mode.** You use Lending Club or a public US credit dataset because it is easy. The counterfactuals end up nonsensical for Indian retail context. The reviewer (especially an Indian academic) catches this in Week 18.

**Mitigation.** Spend **Week 2** (not Week 12) building a synthetic-but-Indian-realistic dataset. Your fintech domain knowledge from Finacle is the moat here. CIBIL, FOIR, employment tenure, EMI burdens, joint applications — none of these mean the same thing in the Lending Club data.

---

## 4. Underlying model is too simple to need governing

**Failure mode.** Logistic regression on 8 features. The governance layer is wrapping nothing. The whole point of the paper feels weak.

**Mitigation.** Use XGBoost or a small neural net. Not for ML novelty — for *making the governance layer meaningful*. A simple linear model has the property that humans can already eyeball it; you need a model where the governance layer adds genuine value.

---

## 5. Committee doesn't accept "artifact" as research contribution

**Failure mode.** "This is excellent engineering, but where is the *research*?"

**Mitigation.** Have a soundness theorem ready. One formal statement, defended properly, beats five hand-wavy claims. The theorem text is already drafted in the project brief; expand it with a proof sketch by Week 8.

---

## 6. Regulatory framing exposed as cosmetic

**Failure mode.** The paper cites EU AI Act and RBI but nothing in the system actually *enforces* a specific clause. Reviewer asks for the exact mapping and you don't have it.

**Mitigation.** Pick ONE clause and map it to ONE artifact field end-to-end. RBI Digital Lending Guidelines Section 6 is already picked. The mapping is already drafted in `design/regulatory/rbi_dl_section_6_mapping.md`. Maintain that mapping in code (not just docs) by Week 11.

---

## 7. OSS launch doesn't happen because the code isn't presentable

**Failure mode.** System works on your laptop. The repo has zero docs, hardcoded paths, no tests. You miss the OSS launch window. Other researchers cannot reproduce your work.

**Mitigation.** Write the README first, in Week 1 (already done — this is it). Update it weekly. Add a `make demo` target by Week 8 that runs the end-to-end flow from a fresh clone.

---

## 8. Paper + product parallelism becomes thrashing

**Failure mode.** Two days on the paper, then three on the code, then realise neither is moving. Context-switching kills both.

**Mitigation.** Time-block at the level of weeks, not days. Phases 1, 2, and 3 in the plan are deliberately sequential. If something has to drop in Phase 3, drop the OSS launch — the paper is more permanent.

---

## 9. Someone publishes essentially this paper first

**Failure mode.** Sudjianto extends his 2026 framework to include customer-side artifacts. Or someone at Microsoft Research / Anthropic publishes a contestability framework first.

**Mitigation.** Post a short preprint to arXiv at Month 4 — even if incomplete. Timestamp matters more than completeness for priority. The full paper can be the journal extension later.

---

## 10. Patent path becomes a tax on the project

**Failure mode.** Spend 40 hours drafting a provisional patent. Miss two weeks of building. Patent is rejected anyway because the prior art is dense.

**Mitigation.** Defer the patent decision until **after** paper submission (Week 19). Then either file in 6 focused hours with a lawyer or skip. Never let the patent gate the paper.

---

## Honourable mentions (low likelihood, high impact)

- **Your guide changes.** Maintain weekly written status updates so any guide-of-record can ramp up in one read.
- **A core dependency breaks** (OPA major version bump, DiCE library deprecated). Pin versions in `pyproject.toml`; keep a snapshot of the working environment.
- **You burn out.** Two-week buffer is built into the plan. If you hit Week 11 and feel cooked, *use* the buffer; don't power through.

## Review schedule

This document is read every Sunday. If any failure mode has materialised, that week's work addresses it before anything else.
