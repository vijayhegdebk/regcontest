# Demo Plan — Third Review (R1-T7: 100% code + Demo)

**Maps to:** PES Third-Review deliverable "100% code implementation – Demo" and R4-6 (final work presented with a demonstration).
**Status honesty:** the demo depends on the completed build. This plan defines the demo *that will be given*; the portal UI mock (`portal/*.jsx`) is the front-end surface and must be wired to the real runtime before this demo is valid.

---

## 1. Demo thesis (what the audience must believe after 6 minutes)
"A rejected loan decision produces a signed, regulation-bound artifact; a customer contestation is re-decided **from that artifact, without re-running the model**, in sub-second time — and when the contestation falls outside the sound region, the system *escalates* instead of guessing."

## 2. Demo environment
- One command up: `docker compose up` (or `make demo`).
- Fresh-clone reproducibility (Premortem #7): a stranger runs it in < 5 minutes.
- Seeded synthetic data so the demo is deterministic and repeatable.

## 3. Demo script (6 minutes, happy path + escalation)

| t | Action | What to show | Says |
|---|---|---|---|
| 0:00 | Submit a personal-loan application (FOIR 0.52 > 0.50) | `/decide` returns **REJECTED** + artifact | "One call returns the decision *and* the artifact." |
| 1:00 | Open the artifact | bound clause (FOIR cap), counterfactuals, appeal path, derivation tree, RBI §6 map, signature | "Self-contained and signed; every §6 clause maps to a field." |
| 2:00 | Verify the artifact | `verify` → signature ✓, completeness ✓, §6 coverage ✓ | "Tamper-evident and complete by construction." |
| 2:45 | Contest **inside region** (reduce existing EMI per CF) | runtime → **APPROVED**, no model call, ms latency | "Re-decided from the artifact alone — the model was never re-invoked." |
| 4:00 | Contest **outside region** (change a non-monotone feature) | runtime → **ESCALATE** | "Outside the sound region we escalate, not guess — this is the safety property." |
| 5:00 | Show the audit store + §6 coverage report | WORM record; weekly coverage report | "Every decision is retained and compliance is mechanically checked." |
| 5:45 | (If time) MRM cockpit view | portal UI showing the same decision/artifact | "Same data, MRM-facing view." |

## 4. Code walkthrough hooks (for ESA overlap)
Point to: `code/decision/` (Alg 1), `code/assembler/` (Alg 2 + gates), `code/redecision/` (Alg 6 — the region test), `code/eval/` (E1–E6). Detailed in `esa/code-walkthrough.md`.

## 5. Failure-safe demo practices
- Pre-record a backup screencast in case of live-demo failure (examiners accept this).
- Have the seeded inputs that reliably produce REJECT, inside-region APPROVE, and ESCALATE.
- Show one *real* metric live (e.g., the redecide latency printed by the runtime) rather than a slide number.

## 6. What the demo deliberately does NOT show
- No claim of real customer data (synthetic only). 
- No agentic multi-agent flow (v2). 
- No cryptographic ZKP verification (v2) — Ed25519 signature only.

## 7. Pre-demo checklist
- [ ] `make demo` works from a fresh clone on a clean machine.
- [ ] Seeded inputs produce all three outcomes deterministically.
- [ ] Artifact verification passes.
- [ ] §6 coverage report shows 100%.
- [ ] Backup screencast recorded.
- [ ] Latency printed live, not just on a slide.
