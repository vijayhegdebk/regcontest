# Architecture / Systems Reviewer — Questions & Defences

A systems-minded reviewer probes design choices, data flow, failure handling, and scalability. Short answer + where it lives.

---

**A1. Why two assembler gates (completeness + §6), and what happens on failure?**
*Short:* The derivation-completeness gate guarantees the structural precondition for soundness; the §6 gate guarantees regulatory coverage. On failure, the assembler refuses to emit and downgrades to manual review — no partial artifact is released. `phase1-report/architecture.md` §5.2.

**A2. Why is the re-decisioning runtime read-only and model-free?**
*Short:* Re-decisioning operates solely on the stored artifact; the module has no model import, which is the physical embodiment of "no model re-query." This also makes it trivially scalable (stateless reads). `esa/code-walkthrough.md` §3.

**A3. Where is the latency budget spent, and is sub-100 ms overhead realistic?**
*Short:* Model inference dominates (~140 ms budget); RegContest overhead (~77 ms budget) is spread across policy, CF generation, derivation, and signing. These are budgets validated under Locust at the Third Review, not yet measurements.
*Backup:* First-deck serving slide; `third-review/performance-evaluation-framework.md`.

**A4. DiCE genetic search is slow — how do you bound the tail?**
*Short:* Capped iterations, CF caching for similar inputs, CF generation only on rejections and in parallel with derivation. The p99 tail is the known risk; caching is the mitigation.

**A5. How is the artifact tamper-evident and reproducible?**
*Short:* Ed25519 signature over canonicalised JSON; content-addressed `decision_id`; pinned model/policy/manifest versions in every artifact, so a decision is reconstructible.

**A6. What is your storage model and why Postgres + content-addressed FS?**
*Short:* Postgres (JSONB) for indexed lookups and the version registry; content-addressed files for artifacts; append-only at app + DB layers; WORM/object-lock for production. Boring, migratable choices.

**A7. How does the system scale?**
*Short:* Decisioning is stateless given pinned versions; the store is append-only; re-decisioning is read-only — so horizontal scaling is natural. Phase-1 tests latency on a single node and does not claim validated throughput at scale.

**A8. How do you handle schema evolution?**
*Short:* `artifact_version` enables runtime compatibility checks; v0.1 is locked; changes go to a separate v0.2 (region-theorem note, `confidence`/`temporal_validity` semantics, PII handling) without mutating v0.1.

**A9. What are the failure modes and how are they contained?**
*Short:* Incomplete tree → manual review; missing §6 coverage → refuse; out-of-region contestation → escalate; dependency bump → isolated adapter + pinned versions. Each is a defined, safe path.

**A10. How is correctness tested, not just designed?**
*Short:* Property-based tests (hypothesis) assert `redecide == oracle` inside the region and no unsound auto-decision outside it; gate-refusal tests for completeness and §6. `esa/technical-questions.md` T15–T16.

**A11. Is the UI part of the system or a mock?**
*Short:* The MRM cockpit is a view layer; the decisioning/re-decisioning path is the real system. Pages wired to the live runtime vs mock are labelled honestly.

**A12. Why OPA rather than embedding policy in the model?**
*Short:* Separation of concerns: declarative, versioned, externally-auditable policy that MRM can read, evaluated independently of the score, with hard constraints dominating lexicographically.
