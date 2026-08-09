# ESA Demo Script (R2-3: PPT + code walkthrough/demo)

A word-for-word-able script for the live demo portion of the ESA. ~6–7 minutes. Pairs with `code-walkthrough.md`. Assumes the build is complete and `make demo` works from a fresh clone.

> Integrity: the demo runs on **seeded synthetic data**. Say so once, up front. Never imply real customer data.

---

## Pre-flight (before the panel joins)
- [ ] `make demo` (or `python scripts/demo.py`) runs clean in `regcontest-vertical-slice/`; for the API flow, `make serve` + the same calls via HTTP.
- [ ] The demo script is self-contained (seeded reject case + contestations built in — no fixture files needed).
- [ ] Backup screencast open in a second tab *(record it before ESA day — still pending)*.
- [ ] Terminal font size large; latency print visible.

## Script

**(0:00) Framing.**
"This demo uses a seeded synthetic Indian-retail-credit dataset — no real customer data. I'll show one decision, its artifact, and two contestations: one the system can soundly re-decide, and one it correctly refuses to."

**(0:30) Decision.**
Run: demo step 1 (or `POST /v1/decide` with the seeded reject case, FOIR 0.61).
"The single call returns the decision — REJECTED — and the contestability artifact together. The rejection is driven by the FOIR hard cap of 0.50."

**(1:30) Inspect the artifact.**
"Here are the four pieces: the bound policy clause (FOIR cap, traced to RBI), the minimal counterfactuals — e.g. reduce existing EMI by ₹2,500 — the pre-computed appeal path with evidence types and SLAs, and the typed causal derivation tree. Note the RBI §6 mapping block: every required clause points to a populated field."

**(2:30) Verify.**
Run: `POST /artifacts/{id}/verify`.
"Signature valid, derivation tree complete, §6 coverage 100%. The artifact is tamper-evident and complete by construction — the assembler refuses to emit otherwise."

**(3:15) Inside-region contestation (the key moment).**
Run: `POST /contest` with `inside_region_contest.json` (reduce existing EMI per the counterfactual).
"Watch the latency print: ‹ms›. The decision flips to APPROVED — and the model was **never re-invoked**. This is the soundness result: the change moves a monotone feature in the approval direction, so the outcome is analytically determined from the artifact."

**(4:30) Outside-region contestation (the safety moment).**
Run: demo step 5 — change a feature outside the monotone set (e.g. `age`).
"Here the system returns ESCALATE — not a decision. The contestation falls outside the sound region, so rather than guess, it routes to manual review. This is the escalation-completeness guarantee."

**(5:15) Phase-2 additions (pick one or two, ~45 s).**
Demo steps 4/6/7/8: an adverse change soundly auto-REJECTED (enlarged region), the drift guard escalating a stale artifact, a one-field Merkle disclosure verifying (and a forgery failing), or the card-limit use case through the same pipeline.

**(6:00) Audit & compliance.**
Run: `POST /v1/artifacts/{id}/verify`, and point at the §6 mapping block in the artifact.
"The artifact is retained and tamper-evident; verification re-checks signature, derivation completeness and §6 coverage — the eval shows 100% coverage over all emitted artifacts."

**(6:15) Cockpit (optional).**
Switch to the portal UI showing the same decision/artifact in an MRM-facing view.
"Same underlying data, presented for a model-risk officer."

**(6:45) Close.**
"To recap: one call produces a signed, regulation-bound artifact; sound contestations are re-decided in milliseconds without the model; unsound ones escalate. All reproducible with `make demo`."

## If something breaks
- Switch to the backup screencast immediately; narrate over it. Do not debug live.
- Have the expected outputs printed so you can point to them.

## Panel-facing honesty notes
- If asked "is this the real model or a stub?": it is the trained monotone XGBoost from `scripts/train_xgb.py`, loaded via `xgb.Booster` from `models/xgb_monotone.json` (transparent monotone-logistic fallback when XGBoost is absent).
- If asked "how fast really?": quote the live print, not the slide budget. Note the slide numbers were measured on the Phase-1 build; the current repo's `make eval` includes Phase-2 certificate generation (overhead p95 ~87 ms, still under the 100 ms target).
