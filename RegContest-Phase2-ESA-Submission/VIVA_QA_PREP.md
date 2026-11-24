# Phase-2 ESA — Viva Q&A Preparation

Every answer points at the run or file that backs it. Where the honest answer is
"we did not do that," say so first — an examiner who catches an overstatement
costs far more than the admission.

---

## A. The mechanism

**Q1. Define contestability-by-construction in one sentence.**
Every automated decision is emitted together with a signed artifact containing
everything needed to re-decide a contestation — counterfactual witnesses, bound
policy clauses, score certificates, an appeal path — so contesting is a
first-class, verifiable operation of the system, not an after-the-fact process
bolted on.

**Q2. What exactly is in the artifact (v0.2)?**
Derived features and the causal derivation tree; the RBI §6-bound clause
outcomes; counterfactual witnesses with validity windows; score certificates
(band labels, no raw scores); the decision and band; policy-bundle / model /
manifest versions; the appeal path with evidence types and SLAs; an agent
trace; a Merkle root over all fields; an Ed25519 signature. No numeric scores,
no cutoffs — that is deliberate (see Q14).

**Q3. Walk me through what happens when a customer contests.**
The runtime verifies the signature; runs the drift check against the current
deployment (stale → escalate with findings); then tries to decide the contested
point from the artifact alone: clause re-evaluation from the manifest,
dominance against witnesses/certificates, and box-bound interval tests. If the
bounds pin one band → that decision, guaranteed. If not → escalate to the
credit officer with the partial findings. `model_invoked` is false on every
path.

**Q4. Difference between witness/dominance mode and the band+box mode?**
Dominance mode (Phase-1) compares the contested point to scored points along
*monotone* features only — sound but narrow. The band+box artifact (Phase-2)
adds exact per-tree interval propagation over a feature box: prune branches the
box cannot reach, sum per-tree intervals across the ensemble. That bounds the
score of *any* point in the box — no monotonicity needed for these bounds.
Both modes ship in `redecision.py`; the Phase-1 mode is kept so the comparison
stays reproducible.

**Q5. So is soundness conditional on monotonicity or not? Slide 6 and slide 14 seem to disagree.**
Two different components. The *box-bound* certificates need no monotonicity —
they are exact interval arithmetic over the trees. The *score-certificate
lattice* (dominance reasoning between scored points) does rely on declared
monotone directions, and the model is constrained + verified monotone on those
features. Slide 6 speaks about the box bounds; slide 14's caveat is about the
lattice mode and the monotonicity verification itself. Escalation completeness
(Theorem 2) holds in both modes: when nothing is provable, we escalate.

**Q6. Where does the "4× larger region" on slide 1 come from?**
From the measured mixed-feature escalation drop. Answered-automatically
fraction goes from 30.8% → 71.7% on German (2.3×), 24.7% → 87.3% on HELOC
(3.5×), 17.7% → 84.9% on Taiwan (4.8×). "About 4×" is the round-number summary
of that 2.3–4.8× range; the per-dataset numbers are on slide 6 and in
`results.json → E4_mixed` vs `E4_band_artifact.mixed`.

---

## B. The numbers

**Q7. How do I know 0 unsound isn't a lucky sample?**
Three supports. Scale: 0 out of 309,600 evaluations across four datasets, three
contestation batteries, and multiple placement arms; the Wilson 95% upper bound
on the unsound rate is 0.213%. Structure: every auto-decision is replayed
against the full-pipeline oracle, and adverse directions are explicitly
included. Proof: the underlying box-soundness property is machine-checked in
Lean 4 (report appendix), and monotonicity of the shipped scorers is verified,
not assumed.

**Q8. Your deck says overhead 87.4 ms p95; the report also shows ~22 ms. Which is it?**
Both are committed measurements of different configurations. 87.4 ms is the
vertical slice's full pipeline (run of 2026-07-04, `eval_results.json`), where
counterfactual search costs ~54 ms p50. The report additionally documents an
optimization pass — batching the counterfactual ray search and screening
candidates analytically against the hard clauses — which cuts the same p95 to
~22 ms **while provably emitting identical artifacts** (witness sets match on
all rejected applications). The deck quotes its own run; both trace to
committed JSON, and both are under the 100 ms target.

**Q9. What about load? Is this deployable at bank scale?**
What's measured: a 500-concurrent-client saturation run on a single host with
4 workers — ~122.5 requests/second on the *generation* path, with `decide` p95
at 3.79 s at saturation; the contest path stays sub-millisecond because it
reads the artifact. What's not: the sustained 30-minute soak test is scripted
but not executed, and none of this is a production capacity claim. The
architectural point: the expensive side is generation (once per decision), the
contested side is cheap and model-free.

**Q10. Why did E1 get *worse* than Phase-1 (79.8 → 87.4 ms)?**
Because certificate generation was added — that is precisely the cost of
enlarging the region. It stayed under the pre-declared 100 ms target, and the
per-stage breakdown (E1b) shows where it goes: counterfactual search ~54 ms,
certificates 7.9 ms, signing 0.2 ms.

**Q11. 13–28% still escalate. Why should I accept that?**
By design, escalation is the sound answer when the artifact cannot prove a
band. The rate is a *tunable knob*: more generation-time model calls (a denser
certificate lattice) buys a lower escalation rate. Zero escalation would mean
either calling the model at contest time (breaks the guarantee) or answering
without proof (unsound). We publish the knob, not just one point on it.

**Q12. How were the datasets chosen, and what does "synthetic" cover?**
German Credit (UCI, 1994), HELOC (FICO Explainability Challenge), Taiwan
credit-card default (UCI/Yeh & Lien) — public, standard credit datasets — plus
a synthetic loan portfolio whose generator and fidelity measurements are
committed. Kaggle-gated sets were skipped deliberately (no redistribution).

**Q13. Are the reported numbers typed into the slides?**
No. The report, notebook and evaluation figures are generated by builders that
read the committed JSON at build time; a missing run fails the build. The deck
is the one hand-written surface, and its figures were cross-checked against
`eval_results.json` and `results.json` before submission (they match; e.g.
87.43 → "87.4", 361/361, 28.333 → "28.3").

---

## C. Trust hardening

**Q14. You sign score certificates into the artifact. Doesn't that leak the model?**
It would with raw scores — which is why v0.2 artifacts carry only decision
*bands* and no numeric cutoffs. Band certificates decide identically to
raw-score ones (0 mismatches measured), and measured extraction fidelity of a
surrogate trained from certificates is substantially *below* an equal-budget
oracle-query attacker — the certificate channel is the weaker one. The full
leakage analysis is in the report.

**Q15. Explain the Merkle selective disclosure like I'm an auditor.**
Every artifact field is hashed as a leaf; the tree root is signed with the
artifact. I give you one field, the sibling hashes on its path, and the signed
root. You recompute the path: if you arrive at the signed root, the field is
exactly what the bank committed to at decision time — and you learned nothing
about the other fields. Forging the value breaks the path; we test both
directions.

**Q16. Why is this not zero-knowledge, and does that matter?**
ZK would prove *predicates* — "the score cleared the cutoff" — without
revealing the field at all. We ship the commitment + selective-disclosure
layer that any such ZK scheme would sit on, and label it exactly that
("pre-ZKP", the Phase-1 plan's "ZKP-amenable" step). Predicates are future
work; claiming ZK now would be false.

**Q17. The drift guard: what exactly triggers, and what does the customer see?**
Four conditions: policy-bundle version change, a bound clause threshold moved,
model version change, counterfactual validity expiry. Graded outcome: valid /
degraded (verifies, but promises need re-checking) / stale (refuse replay,
escalate with findings attached). Tested: FOIR cap 0.50 → 0.40 blocks replay;
a 90-day jump degrades expired promises. The customer gets an escalation
notice with the findings, not a silent wrong answer.

**Q18. Multi-agent flows — are you claiming agentic AI?**
No, and the slide says "scoped honestly." The pipeline decomposes into four
deterministic agents whose outcome is asserted bit-identical to the single-call
pipeline. The contribution is the *provenance* abstraction — an agent trace
with a completeness check — which is what regulated agentic decisioning will
need; autonomy is neither implemented nor claimed.

---

## D. Scope honesty (expect these; answer "No" first)

**Q19. Did you validate with real compliance officers or customers?**
No. E7 is a within-subject, blinded expert-panel protocol — pre-registered
with instrument and analysis plan committed — and it has not been run; it needs
ethics clearance and 20–40 practitioners. No human data is claimed anywhere.
Contestability is ultimately a human-facing property, so this is the largest
open gap, and it is on the limitations slide.

**Q20. Is there a bank deployment or pilot?**
No. Three products run through the identical pipeline on synthetic and public
data at portfolio scale, but that is a simulation. No pilot, no sandbox, no
production figures — slide 14, first column.

**Q21. Is the recourse comparison (slide 12) fair to the baseline?**
The baseline is what rejected applicants actually receive today: top-k
contribution reason codes on an adverse-action notice. The criteria are
mechanical and oracle-checked, not judged. What the comparison does *not* show
is whether humans find our artifacts more useful — that is exactly E7.

**Q22. What would you do differently / what's next?**
Run E7; a shadow-mode pilot; ZK predicates over the commitment; certificate
geometries beyond local boxes; and the journal version merging the Phase-1
mechanism with the Phase-2 region-enlargement extension.

---

## E. Theory

**Q23. State your theorems.**
Theorem 1 (soundness): inside R(A), the re-decision equals the full pipeline's
decision — per-tree interval bounds are exact over a box, the ensemble bound is
their sum, and band pinning implies decision equality. Theorem 2 (escalation
completeness): outside R(A) the runtime escalates — it never answers without a
proof. The box-soundness core (single tree, ensemble, band corollary) is
machine-checked in Lean 4; source is an appendix of the report.

**Q24. What does the Lean proof actually cover — and what doesn't it?**
It proves tree and ensemble box soundness and the band corollary, formalised
over the integers (the argument is order-theoretic and transfers to any
linearly ordered additive group). It does not mechanise the leakage or
placement arguments — those are paper proofs. Stated in the report in exactly
these terms.

**Q25. Why not tile the whole feature space with boxes and be done?**
We built that and it fails, and we publish the failure: a global adaptive
partition decides ~27–32% of volume at low dimension and **zero** decisive
cells at 10 features (depth 8) — with d features, depth δ splits each dimension
only δ/d times, so useful resolution needs depth Θ(d·log 1/ε). Local
certificates around the decision point are not a shortcut; the global
alternative is provably exponential.

---

## F. Fundamentals rapid-fire (one-liners)

- **FOIR** — Fixed Obligation to Income Ratio: (existing EMIs + proposed EMI) / monthly income; the hard clause caps it at 0.50.
- **p95** — 95th percentile latency: 95% of requests complete within this time.
- **Counterfactual witness** — a nearby point with the opposite decision, stored with the artifact as a concrete, achievable recourse target.
- **Monotone feature** — a feature with a declared direction (income↑ never hurts); enforced as a model constraint and verified on the trained model.
- **Ed25519** — an elliptic-curve signature scheme; signs the canonical-JSON artifact so tampering is detectable.
- **Merkle tree** — a hash tree; one signed root commits to all fields, enabling per-field proofs of inclusion.
- **RBI §6** — the disclosure/grievance section of RBI's Digital Lending Guidelines; every artifact maps its clauses to populated fields, and the gate refuses to emit otherwise (361/361 covered).
- **Escalation** — routing to the credit officer with findings when no band is provable: fail-closed behaviour, not failure.
- **Band** — the decision categories (approve / manual-review / reject) delimited by cutoffs; artifacts carry bands, never scores or cutoffs.
- **DFD levels** — Level-0: system as one process with external entities; Level-1: numbered sub-processes (2.1 verify … 2.5 escalate) with stores D1/D2.

---

## G. Curveballs

**Q26. Isn't the artifact just a cached decision?**
No — a cache answers only the point it stored. The artifact answers *new*
points: any contested input whose score interval the certificates pin. It is a
compact, signed proof object over a region, not a memo of one outcome.

**Q27. Can a customer game the system by probing with contestations?**
Finding a change that flips the decision is not gaming — it is recourse, the
system's purpose. Every automated answer stays sound with respect to the
oracle, and adverse changes now auto-reject rather than leak information
through escalation patterns. Model-extraction risk from the answer channel is
the real question — measured and bounded (see Q14). Rate limiting is an
operational concern, out of scope.

**Q28. Why XGBoost/LightGBM and not a neural network?**
Gradient-boosted trees are the operating standard for tabular credit risk,
support monotone constraints natively, and admit *exact* per-tree interval
propagation — which is what makes the certificates sound rather than
approximate. The box-bound construction is defined per tree, so it covers both
families we ship.

**Q29. The model retrains weekly. Does everything break?**
No — model_version_drift marks issued artifacts stale; their holders escalate
with findings instead of getting silently wrong replays. New decisions get new
artifacts. Promises are honoured or explicitly withdrawn — never silently
rotted; that is the drift guard's whole point.

**Q30. What is the single weakest part of this work?**
The absent human evidence. Everything mechanical is measured; whether a real
applicant or credit officer *experiences* better contestability is untested
until E7 runs. Second weakest: monotonicity verification for the lattice mode
is empirical on the shipped models, not symbolic over all inputs. Both are on
slide 14 — an examiner should hear them from me first.

---

## H. Report format (the guide flagged these as likely questions)

**Q31. Why does every page carry a border frame ("square" page format)?**
Department print format, per the reference reports: a single 1pt rule 24pt in
from the page edge on all four sides, on every page including the title page.
In the LaTeX build it is drawn by a kernel shipout hook; in the Word build it
is a page border (Format → Page Borders), so both deliverables match.

**Q32. Is the table of contents hyperlinked?**
Yes — every TOC, List of Figures, and List of Tables entry is a live link to
its section (hyperref; entries render in navy so the links are visible on
screen and print near-black). The same goes for the PDF bookmarks panel.

**Q33. How does the reader get from a claim in the text to the bibliography?**
Every in-text citation marker [n] is a hyperlink that jumps to entry n of the
bibliography — in the PDF and in the Word file (internal bookmark links). All
28 bibliography entries are cited at least once in the body: entries 1–22 in
the Literature Survey and the placement-theory chapter, 23–25 at the
regulatory motivation in the Introduction, and 26–28 at Table 6.1 where the
datasets are introduced. So the mapping "where is this source used" is
navigable in both directions: the survey paragraph names the work, and the
number beside it lands on the full reference.

## The 30-second close

*Every decision emits a signed artifact; a runtime that never calls the model
answers contestations from it — correctly or not at all. Phase-2 grew the
provable region ~4× on three real credit datasets, zero unsound in 309,600
evaluations, added drift detection, selective disclosure, and a second product
through the same pipeline. No human study, no deployment — and the deck says
so.*
