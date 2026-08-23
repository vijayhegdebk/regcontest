# IEEE Phase-2 — Viva / Defence Preparation

Answers are written to be *checkable*: each points at the run that backs it.
Where the honest answer is "we did not do that," it says so — an examiner who
catches an overstatement costs more than the admission ever would.

---

### Q1. Your soundness guarantee assumed a monotone model. Real credit models aren't monotone. Isn't the whole thing inapplicable?

That was the sharpest criticism of the earlier version and it is now answered.
Box certificates compute *exact* per-tree bounds over a feature box by pruning
unreachable branches; summing across trees bounds the ensemble. No monotonicity
is required. Measured effect on mixed-feature contestations (changes drawn from
*all* model features): escalation falls from 69.2/75.3/82.3% to 28.3/12.7/15.1%
on German/HELOC/Taiwan, with no unsound decision observed. `results.json →
E4_mixed` vs `E4_band_artifact.mixed`.

### Q2. You publish signed certificates. Isn't that just handing an attacker a labelled training set?

It would be with raw scores, which is why the artifact no longer contains them.
Certificates carry only a decision *band*, and the artifact carries no numeric
cutoffs at all. Three results: band certificates decide identically to raw-score
ones (proved; 0 mismatches in 14,400 contestations); the certificate set is
simulatable from the contestation answer channel, so it leaks nothing the
answers do not; and any deterministic sound responder with the same coverage
must disclose the same band map. Measured: on real data, surrogates trained
from certificates reach 42–53% decision fidelity against 75–84% for
equal-budget oracle queries — certificates are the *weaker* channel.

### Q3. How do I know the zero-unsound number isn't just a lucky sample?

Three independent supports. It is 0 out of 309,600 evaluations spanning four
datasets, two model families, three cutoff regimes, four contestation
distributions and three placement strategies. The Wilson 95% upper bound on the
unsound rate is 0.213%. And the underlying property is *proved*, not just
sampled: monotonicity is verified statically on all 80 shipped models, and box
soundness is machine-checked in Lean 4.

### Q4. Which theorem is actually mechanised, and over what?

Theorem 1 (box soundness), in `ieee/theory/BoxSoundness.lean`, Lean 4.32.2,
core only — it compiles in ~16 s with no Mathlib. It proves the single-tree
bound, the **ensemble** bound, and the band corollary the runtime calls.
Scope, stated plainly: it is formalised over the integers, not the reals — the
argument is purely order-theoretic and transfers to any linearly ordered
additive group — and the leakage and placement theorems remain paper proofs.

### Q5. Why not tile the whole feature space with boxes instead of clustering them near the decision point?

We implemented exactly that and it fails. A global adaptive KD partition decides
27.1% of domain volume at depth 10 on 5 features, 31.8% at depth 14 for 14× the
cost, and **zero** decisive cells at 10 features, depth 8. With *d* features,
depth δ splits each dimension only δ/d times, so cells stay wide and bounds stay
loose; useful resolution needs depth Θ(d·log 1/ε). The local design isn't a
shortcut — the global alternative is provably exponential. `mesh.json`.

### Q6. Your 500-client latency looks poor for a banking system.

It is a single-host, 4-worker saturation curve for a research reference
implementation, and we label it as such — not a production capacity claim. What
matters architecturally is *where* it saturates: artifact generation, never
contest serving. Contest-time re-decision is ≤0.73 ms p95 from the artifact
alone. We also improved generation this phase: batching the ray search and
screening candidates analytically against the hard clauses cut witness search
58.9→8.4 ms p50, took decide p95 at 500 clients from 10.2 s to 3.79 s, and
raised throughput 78.5→122.5 rps — while emitting *identical* artifacts
(verified: witness sets match on all 257 rejected applications).

### Q7. Have you validated this with actual compliance officers or customers?

**No.** The expert-panel study (E7) is pre-registered with a locked analysis
plan, power calculation, and Krippendorff's α as the reliability measure — and
it has **not been run**. It needs ethics clearance and 20–40 practitioners.
Every deck and report states this. Contestability is a human-facing property, so
this is the single largest gap in the work, and it is why FAccT/AIES-class
venues are out of reach today.

### Q8. Is there a deployment?

No. Three banking products (personal loan, card limit, overdraft) run through
the identical pipeline at portfolio scale — 9,000 applications, 8,342 artifacts,
100% clause coverage, none unsound observed — but that is a simulation on synthetic and
public data, not a bank. No pilot, no sandbox, no production figures.

### Q9. What happened to the robust placement guarantee you mentioned earlier?

A proposed bound of (1/m)(1−1/e)·OPT_robust turned out to be **false**, and we
report that. Counterexample: with two distributions and budget 1, mixture-greedy
selects a candidate whose robust value is 0.02 while the robust optimum is 0.5 —
the claimed floor demands 0.158. Its proof sketch also contains a false step. We
replaced it with the guarantee that *is* provable — greedy on the mixture
achieves (1−1/e)·OPT_robust on the **average** objective — and publish the
robust arm's measured worst-case behaviour instead of a bound it doesn't satisfy.

### Q10. What would you do next, and what is this worth as a publication?

Next: run E7; secure a shadow-mode pilot; mechanise the leakage and placement
theorems in Mathlib; find a certificate geometry that beats local boxes without
the exponential blow-up. On publication, calibrated rather than aspirational: an
independent hostile re-review scores the manuscript 8.9/10, with Tier-1 IEEE at
50–60% single-cycle and ~72% across two cycles, Tier-2 ~92%, IEEE Access ~88%.
FAccT/AIES stays blocked until the panel runs.

### Q11. How do you know your own reported numbers are real?

Because the documents cannot be built without the runs. The report, the decks
and the notebook all read `ieee/experiments/*.json` at build time; none of them
contains a typed-in figure, and a missing run fails the build rather than
emitting a stale one. Anyone can re-derive the whole set with
`bash ieee/artifact/reproduce.sh` and diff it against the claims ledger.

---

## One-line summary if you only get thirty seconds

*Every decision emits a signed artifact; a runtime that never calls the model
answers contestations from it — correctly or not at all. Across four credit
datasets and 309,600 adversarially sampled evaluations, no unsound answer observed.
It has no human study and no deployment yet, and we say so on the slide.*
