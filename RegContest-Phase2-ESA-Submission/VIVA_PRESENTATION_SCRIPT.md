# Phase-2 ESA — Presentation Script (20 minutes)

Deck: `PES2PGE24DS217_Phase2_ESA_Review_PPT_PES.pptx` (16 slides)
Demo: `presentations/esa2/RegContest_ESA2_Demo.html` (browser, offline) or `scripts/demo.py` in `regcontest-vertical-slice/`

Speaker: Vijay Hegde BK · SRN PES2PGE24DS217 · Guide: Dr. Pulkit Dwivedi · May – October 2026

**Time budget at a glance**

| Slides | Section | Time |
|---|---|---|
| 1–2 | Opening + agenda | 1:30 |
| 3–4 | Phase-1 recap + mandate | 3:00 |
| 5–6 | Core idea + core result | 4:30 |
| 7–10 | Drift, agents, crypto, second use case | 5:00 |
| 11–12 | Measurements + recourse quality | 2:30 |
| 13 | Demo | 2:00 |
| 14–15 | Limitations + conclusion | 1:30 |
| 16 | References (don't present) | — |

The **bold line** in each block is the one sentence to land even if you cut everything else.

---

## Slide 1 — Title (0:30)

> Good morning. I'm Vijay Hegde BK, and this is my Phase-2 end-semester assessment of RegContest — contestability-by-construction for banking AI decisions.
>
> Phase-1 built a mechanism where every automated credit decision ships with a signed artifact, and contestations are re-decided from that artifact alone — provably, without calling the model. **Phase-2's job was to make that provable region wide enough to be useful, and this deck shows each scoped item delivered and measured.**

## Slide 2 — Agenda (1:00)

> Six things in twenty minutes. Where Phase-1 left off — including its one honest gap: about three-quarters of contestations escalated to a human. The Phase-2 mandate — the six items our own Phase-1 deck scoped. The core result — escalation on mixed-feature contestations drops from 69–82 percent to 13–28 percent on three real credit datasets, still with zero unsound decisions observed. Then trust hardening, generality, and a live demo.
>
> One ground rule I'll hold throughout: **every number on these slides is a real measurement from a committed, seeded run — nothing here is a target dressed up as a result.**

## Slide 3 — Where Phase-1 left off (1:30)

> Quick recap. In Phase-1, every decision co-emits a contestability artifact: counterfactual witnesses, the RBI Section-6-bound policy clauses, an appeal path, and a causal derivation tree — all signed. A separate runtime re-decides contestations from the artifact with no model access, and it is provably sound inside a region we call R-of-A. We measured 100 percent oracle agreement inside that region and zero unsound automatic decisions.
>
> But we also stated the gap plainly: dominance certificates only work along features with a declared monotone direction. Touch any other feature and the runtime has nothing to compare against, so it must escalate. **On real credit data that meant 69 to 82 percent of mixed-feature contestations went to a human — safe, but narrow. Enlarging that region soundly is Phase-2's core problem.**

## Slide 4 — The mandate (1:30)

> These are the six items from the final slide of the Phase-1 ESA — I'm grading Phase-2 against our own stated scope, not a retrofitted one.
>
> Region enlargement: done and measured. Recourse-drift detection: done and tested. Multi-agent flows: done, scoped honestly as provenance, not autonomy. Cryptographic verifiability: done as the pre-ZKP step — commitment plus selective disclosure. Second use case: done and measured. The sixth — user study and bank integration — is split: **the study protocol is pre-registered but not run, and there is no bank deployment; I'll say exactly that again on the limitations slide.** Full item-to-evidence traceability is in PHASE2.md.

## Slide 5 — Core idea: score certificates (2:30)

> Here is the one idea to take away from this viva. At artifact-generation time — the only time the model may be called — we score a small lattice of points: the base application, every counterfactual witness, and graded points between them. Ten to twenty points. We sign those scores into the artifact as certificates.
>
> At contest time, monotonicity turns each certificate into a bound on the *new* point's score — in both directions. If the contested point dominates a certificate, its score is at least that certificate's score; if it clears the approve cutoff, approve — guaranteed. If a certificate dominates it, its score is bounded above; below the review cutoff means reject — guaranteed. And when the two bounds pin the score inside one band, that's a guaranteed manual-review decision — adverse moves became decidable too, which Phase-1 couldn't do at all.
>
> **If the interval spans a cutoff, we escalate — Theorem 2, escalation completeness, is untouched: the runtime answers correctly or not at all.** And the re-decision module still imports no model — soundness stays structural, not statistical.

## Slide 6 — Core result (2:00)

> Did it work? Same experiment, both runtimes. On German, HELOC, and Taiwan — three public credit datasets — mixed-feature escalation falls from 69.2, 75.3, and 82.3 percent to 28.3, 12.7, and 15.1 percent. The box-certificate construction drops the monotonicity requirement for these bounds entirely — it computes exact per-tree interval bounds over a feature box.
>
> **The region roughly quadrupled; the guarantee did not move: zero unsound automatic decisions in 309,600 tested evaluations.** And it's verified two ways — every auto-decision is replayed against the full-pipeline oracle, plus five hundred randomized multi-feature contestations, including adverse directions, assert re-decide equals oracle in the test suite.

## Slide 7 — Drift guard (1:30)

> An artifact is a promise: reduce your EMI to this number and you will be approved. De Toni and colleagues proved that time invalidates such promises — the bank tightens a cap, retrains, or the window simply passes. Replaying a stale promise is the failure mode.
>
> So the runtime now checks four drift conditions — policy bundle, clause thresholds, model version, counterfactual expiry — and the verdict is graded, not binary: valid replays freely; degraded still verifies but flags expired promises; **stale refuses to replay and escalates with the findings attached — the system fails closed.** Tested concretely: tighten the FOIR cap from 0.50 to 0.40 and the old counterfactual will not replay.

## Slide 8 — Multi-agent flows (1:00)

> The decision pipeline now runs as four deterministic agents — intake, policy, scoring, adjudication — and the artifact records an agent trace: who consumed which inputs, who produced which outputs, with a trace-completeness check mirroring the derivation-completeness gate.
>
> **Honest scoping: the flow's outcome is asserted bit-identical to the single-call pipeline — this demonstrates the provenance abstraction agentic decisioning needs, it is not a claim of autonomous agents.**

## Slide 9 — Cryptographic verifiability (1:30)

> Every artifact field becomes a leaf of a Merkle tree; the root is signed with the artifact. Disclosure is one field, its inclusion proof, and the signed root — an ombudsman or auditor verifies that field without seeing the rest of the file.
>
> Tested both ways: round-trip verification passes for every field, and forging a disclosed value — flipping rejected to approved — fails verification. **This is the pre-ZKP step Phase-1 called "ZKP-amenable": commitment plus selective disclosure; zero-knowledge predicates remain future work, and the slide says so.**

## Slide 10 — Second use case (1:00)

> Generality by manifest, not copy-paste. Everything use-case-specific — features, monotone directions, hard clauses, cutoffs, evidence catalog — moved into one declarative manifest. The pipeline code is untouched and shared.
>
> **A card-limit product runs through the identical pipeline: a 4.8-times-income limit request is rejected, contested, and re-approved at a lower limit with no model call — 300 randomized oracle checks, zero unsound.**

## Slide 11 — Measurements (2:00)

> The experiment table. E1: artifact plus certificate generation costs 87.4 milliseconds at p95 over inference — under the 100-millisecond target; the honest note is that this rose from Phase-1's 79.8 because certificate generation was added — that's the price of the bigger region. E1b shows where time goes: counterfactual search dominates at about 54 milliseconds. E2: re-decision runs at 0.83 milliseconds median with model_invoked equal to false — **the claim that matters is not speed, it's that contest-time needs no model access at all.** E3: zero unsound in 309,600 evaluations against the oracle. E4 you've seen. E5: RBI Section-6 clause coverage, 361 of 361 artifacts.
>
> Thirty-four of thirty-four tests pass, and `make eval` reproduces this table from a fresh clone.

## Slide 12 — Recourse quality (1:00)

> How good is the recourse itself? Against the adverse-action reason codes a rejected applicant gets today, on four mechanical criteria: our recourse always names a concrete numeric target, provably flips the decision when replayed through the oracle, concerns an actionable feature, and maps to an evidence type with an SLA. The baseline scores zero on three of the four.
>
> **The human half — does this actually help real applicants — is experiment E7: pre-registered, not run, and I claim no human data.**

## Slide 13 — Demo (2:00)

> (Open `RegContest_ESA2_Demo.html`. If time is short, walk steps 1, 3, and 4 only.)
>
> Step one: a loan application with FOIR 0.61 is rejected; the artifact now carries certificates, cutoffs and a signed Merkle root. Step two: the applicant reduces EMI below the witness — approved from the artifact in about a millisecond. Step three is new in Phase-2: the applicant's EMI *rises*; the certificate's upper bound stays below the review cutoff, so the rejection is provable — Phase-1 escalated this exact case. Step four: the FOIR cap is tightened after issuance; the drift guard refuses the replay. Step five: selective disclosure verifies one field and rejects a forged one. Step six: the card-limit product, same pipeline.
>
> **The line to watch on every re-decision: model_invoked = false.**

## Slide 14 — Limitations (1:00)

> Stated openly. 13 to 28 percent of mixed contestations still escalate — nonzero by design; certificates cannot pin every band. The score-certificate mode's soundness is conditional on monotonicity. All data is synthetic or public — there is no bank deployment. Disclosure is commitment-based, not zero-knowledge. The sustained 30-minute load test hasn't run — a 500-client saturation run is measured, and the headline timing figures are single-process.
>
> **Next, beyond this M.Tech: run E7, zero-knowledge predicates, and treating the certificate lattice as a tunable knob — more generation-time model calls buy a smaller escalation rate.**

## Slide 15 — Conclusion (0:45)

> To close. Phase-1 proved the mechanism; Phase-2 made it wide, durable, and portable. The provable region answers roughly four times more contestations at the same zero-unsound guarantee; stale recourse is caught, not replayed; any artifact field can be proven to a third party without revealing the rest; and a second banking product runs by swapping one manifest.
>
> **Sixty-nine-to-eighty-two down to thirteen-to-twenty-eight; zero unsound in 309,600; four datasets, thirty-four tests. Thank you — questions welcome.**

## Slide 16 — References

> (Leave on screen during Q&A; don't present it.)

---

## If you only get 30 seconds

> Every decision emits a signed artifact; a runtime that never calls the model answers contestations from it — correctly or not at all. Phase-2 grew that provable region about four-fold on three real credit datasets, with zero unsound answers observed in 309,600 evaluations, plus drift detection, selective disclosure, and a second product through the same pipeline. No human study and no deployment yet — and the deck says so.

## Delivery notes

- The numbers to have cold: **69–82 → 13–28 · 0 / 309,600 · 87.4 ms p95 · 0.83 ms re-decision · 361/361 · 34/34 tests · 654 contestations replayed**.
- When challenged, reach for the evidence pointer, not adjectives: every claim maps to `eval_results.json`, `results.json`, or `tests/test_phase2.py`.
- If a claim is questioned that we did NOT make (deployment, user study, production latency), the answer starts with "No — and we say so on slide 14."
- Do not skip the honest notes on slides 11/12/14 to save time — they are the examiners' favourite checks, and pre-empting them is the strongest move in the room.
