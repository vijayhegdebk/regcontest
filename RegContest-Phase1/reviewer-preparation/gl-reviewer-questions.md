# Great Learning Reviewer — Questions & Defences

GL reviewers (two panel members at ESA) weigh deliverable cadence, demo-ability, base-paper replication, and reproducibility. Short answer + backup + trap.

---

**G1. What is your base paper, and have you replicated its results?**
*Short:* CAS (arXiv:2506.01662) as primary; Sudjianto 2026 as secondary. We replicate a CAS-style contestability assessment on our decisions as a baseline; Phase-2 is the novelty extension.
*Trap:* GL's model is base-paper-centric — frame replication explicitly, don't dismiss it.

**G2. Can you demo end-to-end from a fresh clone?**
*Short:* Yes — `make demo` / `docker compose up`; seeded inputs produce REJECT, inside-region APPROVE (no model), and ESCALATE deterministically. Backup screencast ready.
*Backup:* `esa/demo-script.md`, `third-review/demo-plan.md`.

**G3. Show me the code behind the demo, not just the UI.**
*Short:* `code/redecision/runtime.py` (the region test; note no model import), `code/assembler/` (the §6 gate), `code/eval/` (results). The cockpit is a view over this.
*Backup:* `esa/code-walkthrough.md`.

**G4. Are these results or targets?**
*Short:* Targets are labelled as such; measured results come from `make eval` and are reported as distributions with hardware/seed. We never present a target as a measurement.

**G5. Is the second use case (card limit) real?**
*Short:* It is a deliberate schema *stub* demonstrating the manifest abstraction; only personal loan is fully exercised in Phase-1. We say so explicitly.

**G6. Where is the agentic system the name implies?**
*Short:* v1 governs a single model; RegContest is the contestability infrastructure agentic decisioning needs. Multi-agent is v2. Title reframed to "agentic-ready."

**G7. Is the publication requirement on track?**
*Short:* arXiv preprint at Month 4 for priority; workshop submission to FAccT/AIES/ICAIF; draft in `journal-draft/`.

**G8. Reproducibility — can another student rebuild this?**
*Short:* Pinned `pyproject.toml`, seeded generator, deterministic split, `make demo`/`make eval`, OSS repo with a README that gets a stranger running in under five minutes.

**G9. What's the cadence risk and your mitigation?**
*Short:* 25 h/week alongside a job; mitigations are the two de-scopes, a two-week buffer, and sequential (not interleaved) build/eval/write phases.

**G10. What did you do when a library broke / a bug appeared?**
*Short:* We pin versions and isolate adapters (one module per external tool), so a DiCE/OPA bump touches one file; we troubleshoot independently per the GL expectation.
