# RegContest final review — speaker script

**RegContest: Contestability-by-Construction for Regulated Banking AI**
Vijay Hegde BK · PES2PGE24DS217 · Guide: Dr. Pulkit Dwivedi · M.Tech in Data Science and Artificial Intelligence, PES University
Final review (Phase 2 End Semester Assessment, covering Phase 1 and Phase 2) · 30-minute online slot (screen share)

This is the text to say, slide by slide. It is written to be spoken at about 140 words per minute.
Slide numbers and titles are those of `deck/slide_index.json`; demo step ids, titles and cue lines are those of
`demo/ui/js/rc.story.js`. Clicks, pre-flight and fallbacks are in [`../demo/DEMO_PLAN.md`](../demo/DEMO_PLAN.md);
questions are in [`FINAL_QA_PREP.md`](FINAL_QA_PREP.md).

How to read a slide block: the quoted text is what you say; the **bold sentence** inside it is the line that must land
(slow down, look at the camera); "If asked here" points to the prepared answer.

## Time budget

| Clock at end | Part | Slides / steps | Minutes |
|---|---|---|---|
| 0:35 | Opening | Slides 1–2 | 0:35 |
| 2:30 | Problem and gap | Slides 3–5 | 1:55 |
| 5:20 | The idea and the design | Slides 6–9 | 2:50 |
| 7:40 | How it is proved; trust and generality | Slides 10–12 | 2:20 |
| 8:55 | Data, technologies, hand-over to the demo | Slides 13–15 | 1:15 |
| 15:25 | Live demonstration | Steps 1–12 | 6:30 |
| 16:55 | Code walkthrough | two files | 1:30 |
| 19:00 | Evidence | Slides 16–18 | 2:05 |
| 20:30 | Progress, limitations, publication | Slides 19–21 | 1:30 |
| 21:00 | Close | Slide 22 | 0:30 |
| 30:00 | Questions | Slide 23 and the appendix on request | 9:00 |

There is no slack inside the 21 minutes: joining, granting screen share and three window switches come out of the nine minutes for questions. If you are more than 30 seconds behind at the 9:00 checkpoint, drop the "Add" lines of steps 2, 6 and 9 (about 25 seconds).

Slides 1–21 take 12:30 in this script and Slide 22 another 0:30. The deck is built from this file: the presenter notes
of every main slide are the quoted text below, and the per-slide targets in `deck/slide_index.json` (field `seconds`) are
the times in the headings. If you change a line here, rebuild the deck (`node deck/build_final_review_deck.js`) so the
notes follow. On the presenting laptop there is no Node: edit the notes pane in PowerPoint instead, and repeat the change here.
Three checkpoints to watch on the clock: **start the demo by 9:00, be back on Slide 16 by 17:00, say
"thank you" by 21:00.**

Order: the code walkthrough comes straight after the demonstration, while the panel still has the running system in
mind; the agenda on Slide 2 shows the same order. If the panel asks to see the slides through first, move the "Code
walkthrough" block to after Slide 22 unchanged and end Slide 22 with "I will now show the code, and then I welcome your
questions."

## The three sentences that must land

1. **Every automated credit decision co-emits a signed contestability artifact: it is emitted with the decision, never
   reconstructed afterwards. Where a complete artifact cannot be built, no automatic decision is released and a human
   decides.**
2. **The model is consulted only at decision time. At contest time it is never called, and the runtime decides correctly
   or not at all.**
3. **On the vertical slice escalation fell from 72.94% to 17.89% over 654 random contestations, and no unsound automatic
   decision was observed in 309,600 tested evaluations. The user study, a bank deployment and the sustained load run
   were not done.**

If the panel remembers only these three, the review has worked.

---

## Slide 1 — RegContest: Contestability-by-Construction for Regulated Banking AI (0:20)

> Good morning. I am Vijay Hegde BK. This is the final review of my M.Tech project, RegContest, guided by
> Dr. Pulkit Dwivedi. It covers both phases.
> **Every automated credit decision leaves a signed record the customer can contest, without re-running the model.**

Say "Good afternoon" if your slot is after noon.

## Slide 2 — What you will see (0:15)

> Slides first, then a live demonstration with a short code walkthrough, then the evidence, the limits and your
> questions. **Every figure is a measurement from a committed, seeded run; none is a production claim.**

## Slide 3 — Decided in seconds, contested in days (0:40)

> A bank's model can reject a loan in seconds. Contesting it is a manual grievance loop that takes days.
> That contrast is motivation, not a measurement. Regulation already requires adjacent protections: a grievance
> channel under RBI's digital-lending rules, an explanation under Article 86 of the EU AI Act, a notice of reasons.
> None prescribes a mechanism to contest at decision time. The customer has no handle, the bank no cheap redress,
> the regulator no per-decision evidence.
> **The problem: make every automated credit decision contestable from the moment it is made, and re-decidable
> without re-running the model.**

If asked here: "Where does 'days' come from?" It is illustrative; see Q&A 34.

## Slide 4 — Abstract and scope (0:30)

> With each automated decision the bank emits a signed artifact: counterfactuals, the regulation-bound clauses, an appeal path
> and a derivation tree. A separate runtime answers a contest from that artifact alone. It never calls the model and
> escalates whatever it cannot prove.
> **The scope is deliberately narrow: one personal-loan slice bound to five RBI grievance-redressal obligations,
> monotone gradient boosting, four datasets.** Real bank data, deployment and the user study are outside it.

## Slide 5 — Literature survey and the research gap (0:45)

> The literature falls into three groups. First, bank-side runtime governance: Szpruch and colleagues, the second
> base work, then MI9 and Policy Cards. They govern the bank's own agents at run time, but the affected customer gets
> no handle. Second, contestability research: Moreira and colleagues, my primary base work, set out what a
> contestable system needs, and Leofante and colleagues argue for computational argumentation. Neither gives a
> mechanism at decision time. Third, recourse: DiCE produces counterfactuals after the fact, and De Toni and
> colleagues show that recourse can expire.
> **The gap: nobody gives the customer a decision-time, verifiable mechanism that re-decides a contest soundly
> without the model.**

If asked here: "Is this just DiCE with a signature?" See Q&A 2 and 40. "Which is your base paper?" See Q&A 56.

## Slide 6 — Objectives and contributions (0:40)

> Phase 1 gave four contributions: the by-construction artifact; the soundness of the re-decidable region, as two
> theorems; a derivation tree checked for completeness; and grievance-redressal obligations enforced in code, not in
> a document.
> **Phase 2 is the novelty phase: certificates that enlarge the region the runtime can decide, and a leakage-minimal
> artifact.**
> Around them: a drift guard, verifiable disclosure, a second use case, and a machine-checked proof. Today's demo runs
> the reference implementation, with score certificates; box and band certificates and the four-dataset results are
> the Phase-2 harness described in the report. XGBoost, signatures and FastAPI are reused engineering.

## Slide 7 — The idea: the contestability artifact (0:40)

> This is the idea in one picture. Every automated decision co-emits a signed envelope. Inside are four components from
> Phase 1: minimal counterfactuals, the policy clauses bound to regulation, a pre-computed appeal path, and a
> causal derivation tree. Phase 2 added certificates and a Merkle root over the fields. Three readers use the same
> record. The customer reads what would change the decision. The officer reads why. The auditor verifies it without
> the model. **It is emitted with the decision, never reconstructed afterwards. That is what by construction means.**

## Slide 8 — Design approach, constraints, assumptions (0:40)

> I considered three designs. A post-hoc explanation explains a decision but cannot re-decide it. Re-running the
> model on appeal needs the model, the pipeline and time, and the answer is not auditable. The by-construction
> artifact re-decides from a signed record, so I chose it.
> **It has a real cost: escalation is never zero, and it needs a monotone-constrained or tree model.**
> Soundness rests on four assumptions: the artifact records every input; hard clauses are monotone thresholds; the
> scorer is monotone on the declared features; the decision rule is monotone in the score.

If asked here: "What if an assumption fails?" See Q&A 8.

## Slide 9 — Architecture: Phase 1 + Phase 2 (0:50)

> Read it as two bands. The top band is decision time. The application goes through the bank's own stack, and in
> the same request the assembler builds the artifact. It has two refusal gates: it will not emit an artifact with an
> incomplete derivation tree, or with incomplete obligation coverage. The bottom band is contest time. The runtime
> checks the signature, the drift guard, the region, the policy clauses and the certificate bounds. Then it approves,
> rejects, sends to manual review, or escalates to an officer who runs the full pipeline.
> **The model is consulted only at decision time. At contest time it is never called.**
> Amber marks what Phase 2 added.

## Slide 10 — Why model-free re-decision is sound (0:50)

> This is the score axis with the two cutoffs: 0.40 for review and 0.50 for approval. From the artifact, the runtime
> computes bounds on the new score. Lower bound at or above the approval cutoff: approve. Upper bound below the
> review cutoff: reject. Bounds that straddle a cutoff: escalate. The bounds come from monotone dominance: a position
> at least as good as a point the model already scored cannot score lower.
> **Theorem 1: inside the re-decidable region, the runtime equals the full pipeline. Theorem 2: outside it, the
> runtime always escalates. Correctly, or not at all.**

If asked here: the full statements are on Slide 37 — Theorems in full.

## Slide 11 — Phase 2: enlarging the provable region (0:50)

> In Phase 1 the runtime could prove only one thing: that a contest dominates a counterfactual witness. So most
> contests escalated. Phase 2 adds two certificates. Score certificates are a signed lattice of points the model
> scored at decision time. They give a lower and an upper bound, so adverse moves and the manual-review band become
> decidable. Box certificates give exact per-tree interval bounds, and the changed feature need not be monotone.
> **On the vertical slice, escalation fell from 72.94 percent to 17.89 percent over 654 contestations.**
> On the three public datasets, mixed-feature escalation was 69.2, 75.3 and 82.3 percent with dominance certificates
> alone, and 28.3, 12.7 and 15.1 with box certificates.

## Slide 12 — Phase 2: trust and generality (0:40)

> Three additions for trust. The drift guard: when policy or model changes, old artifacts are stale and are never
> replayed. In the ablation with the guard off, 55 of 2,891 automatic replays were unsound; with it on, every stale
> replay escalated. Verifiable disclosure: one field with a Merkle proof, and, in the reference implementation, a
> zero-knowledge dominance proof that takes 0.5 to 0.9 seconds to build.
> **The multi-agent trace is provenance, not autonomy: the outcome is identical to the single pipeline.**
> And a card-limit product runs through the same code by manifest.

## Slide 13 — Data and model (0:35)

> The slice model is trained on 8,000 disclosed synthetic Indian retail applications; the slice evaluation draws 400
> fresh ones. A public Kaggle loan-approval set of 4,269 rows, mapped to the same five features with two of them
> synthesised, is used for fidelity and model comparison. The Phase-2 battery uses UCI German Credit, FICO HELOC and
> UCI Taiwan Default; the HELOC figures describe the 7,087 retained rows.
> **Monotonicity costs accuracy and buys provability: on the Kaggle set, 0.993 AUC unconstrained against 0.957
> monotone, about 3.6 AUC points.**

## Slide 14 — Technologies used (0:15)

> Everything on the left runs today; the reference implementation has 75 passing tests. **The right-hand column is a
> production design target: OPA and Rego, DiCE, an MLflow registry. The slice does not use them.**

## Slide 15 — Demonstration: twelve steps, three acts (0:25)

> Now the live demonstration: one story, twelve steps, three acts. The decision, the contest, and trust. It runs on
> the unmodified reference implementation. The bank is fictional and the applicants are synthetic.
> **Please watch one counter: model calls at contest. It stays at zero.**

---

## Live demonstration (6:30)

Clicks, what to point at, and what to do if something fails: [`../demo/DEMO_PLAN.md`](../demo/DEMO_PLAN.md).
One press of the Right-arrow key performs each step. Say the cue line while the step plays; the cue is also shown in
the story rail, so you never have to memorise it. Add at most the lines given here.

Hand-over (say while switching to the browser window):

> I am leaving the slides. Everything you see now is computed live by the reference implementation on this laptop.

### Step 1 — meet: Meet Priya (0:20)

> This is the loan app of Meridian Retail Bank, a fictional bank. Priya, a designer in Pune, is applying for a personal loan to consolidate her bike loan.

Add: "Income 62,000, existing EMIs 14,000, requested EMI 12,000, CIBIL 706."

### Step 2 — apply: She submits; the bank decides (0:50)

> Watch the middle panel. First the bank's own stack runs: intake, the FOIR policy check, the credit model, the decision rule. Then, in the same request, RegContest builds the contestability artifact. The model is consulted now, at decision time; her contest will not need it.

Add: "Thirty model calls: one to score, nineteen to verify counterfactuals, ten to score certificate points."

### Step 3 — notice: Rejected, with the means to contest (0:40)

> She is rejected. But look at what she receives: the clause that was checked, indicative factors, and three precise changes, each already verified to flip the decision.

Add: "The factors are indicative; the three changes are what was verified. Compare shows the reason-code notice she would get today." (click the Compare bar at the bottom of the phone, then click it again to close)

### Step 4 — bankview: What the bank officer sees (0:20)

> On the bank's side nothing is waiting for a human. The officer's case file shows the same signed record the customer holds.

### Step 5 — contest: Priya closes her bike loan and contests (0:25)

> Priya closes her bike loan. Her existing EMI falls from 14,000 to 9,800, exactly the first option the artifact offered, and she attaches the closure letter.

Add: "The letter is declared here, not verified."

### Step 6 — redecide: Re-decided from the artifact alone (0:40)

> Approved, in about a millisecond, and the model was not called. Her new position is at least as good as a point the model already scored 0.525 at decision time. Because the model is monotone, that is a proof, not a prediction.

Add: "Five checks: signature, drift, region, policy, bounds. And the counter: model calls at contest, zero."

### Step 7 — escalate: A change the artifact cannot prove (0:35)

> Now a different claim: her credit score has improved to 760. No certificate lies along that axis, so nothing can be proven. The runtime does not guess. It hands the case to a human, with the reason attached.

Add: "The proven range starts at 0.142 and has no upper bound."

### Step 8 — officer: The officer decides, with the model (0:40)

> The loan officer runs the full pipeline on the new figures. This path does call the model; it approves, and a fresh signed artifact is issued for the new figures. A human decides exactly where the mathematics stops.

Add: "The model scores the new figures 0.895; contest still shows zero."

### Step 9 — drift: The bank changes policy (0:40)

> Promises age. If the bank tightens the FOIR cap from 0.50 to 0.40, every artifact issued under the old cap is stale. The contest that was approved a minute ago is now refused and sent to a human.

Add: "The refusal names its reason: the artifact is stale, because the policy changed." The amber chip and the 0.40 cap stay on screen while you talk; the
cap goes back to 0.50 by itself when you press Right-arrow for step 10.

Add, once, here or at step 3: "The 0.50 cap is the fictional bank's own credit policy, not an RBI limit."

### Step 10 — audit: The auditor verifies, without the model (0:25)

> An auditor needs neither the model nor the bank's word. Signature, derivation completeness, obligation coverage and the Merkle root all verify from the artifact alone.

Say "mapped", not "discharged" or "compliant". If asked about the labels 6.1 to 6.5: Q&A 54. If asked why label 6.4
shows "declared" instead of a tick: "Retention is declared by the slice; this demo keeps artifacts in memory, so no field
can show it."

### Step 11 — tamper: Tamper, and disclose just one field (0:35)

> Change one field and verification fails. And the bank can disclose a single field, only the decision, with a proof, revealing nothing else.

Before pressing, say "watch the right pane". Then: "I changed rejected to approved: signature and Merkle root both fail."

### Step 12 — close: What you just saw (0:20)

> Everything on the left came from the system running in front of you. The middle column is the committed evaluation run. The right column is what this project has not done.

Add: "Model calls at decision, 30. At contest, 0."

In the offline replay the cue reads "the recorded run of the real system"; read it as shown.

Hand-back (say while switching to the editor):

> That is the mechanism running. Ninety seconds now in the code that makes those two claims true.

## Code walkthrough (1:30)

Have both files open in the editor before the review (see DEMO_PLAN.md, "Code walkthrough"). Line numbers refer to the
submitted `regcontest-vertical-slice/regcontest/`.

> This is redecision dot py, the whole re-decision runtime, one hundred and fifty-two lines. Look at the imports at
> the top: drift, certificates, manifests, policy, signing. There is no model import. This module cannot call the
> model.
>
> Now the function redecide. The order is the order you saw on screen. Signature first. Then the drift guard. Then
> the region test. Then the hard policy clauses, re-evaluated analytically. Then the certificate bounds: lower bound
> at or above the approve cutoff, approve; upper bound below the review cutoff, reject.
> **And the last return is an escalation. There is no default approve and no default reject.**
>
> The second file is assembler dot py, the function generate artifact. It has two refusal gates. If the derivation
> tree is not input-complete, it raises. If the obligation mapping is incomplete, it raises. No partial artifact is
> ever released.

If asked for the box-certificate code: it is in the submitted Phase-2 notebook, section 1.3 (see the code route in the Q&A file).

Then switch back to the slides: "Back to the slides, for the measured evidence."

---

## Slide 16 — Results: soundness and region (0:50)

> On the left, the vertical slice. Of 654 random contestations, Phase 1 auto-decided 177 and escalated 477: 72.94
> percent. With certificates, 537 are auto-decided and 117 escalate: 17.89 percent. On the right, mixed-feature
> escalation on the three public datasets: 28.3, 12.7 and 15.1 percent with box certificates.
> **No unsound automatic decision was observed in 309,600 tested evaluations.**
> That is an observation. For untested inputs, the guarantee rests on the theorem under its assumptions. Inside
> the region, the runtime agreed with the full pipeline 453 times out of 453. On the slice, 39 of 400 applications
> had no verified way back; the gate refused the artifact and the case goes to a human, so the 361 of 361 is coverage
> over the artifacts that were emitted.

If asked here: "Is zero observed a proof?" See Q&A 7. "What happened to the 39?" See Q&A 58.

## Slide 17 — Performance evaluation (0:40)

> Performance, with the evidence base named each time. On the vertical slice, the artifact adds 87.43 milliseconds
> at the 95th percentile; most of it is the counterfactual search. In the Phase-2 code base, where the counterfactual
> search is batched and pre-screened, it is 22.0 milliseconds, on synthetic applications.
> **Re-decision on the slice takes 0.83 milliseconds at the median and 0.99 at the 95th percentile, single process,
> model not invoked.**
> Under load on one machine, 500 concurrent clients gave 122.5 requests per second, a decide p95 of 3.79 seconds and
> 120 errors. The sustained thirty-minute run was not executed.

## Slide 18 — Comparison with existing systems (0:35)

> Two comparisons. Against today's reason-code notice, on four mechanical criteria: quantified, verified to flip,
> actionable, and mapped to evidence. The artifact scores 100 percent on all four. The baseline scores 71.5 percent
> on actionable and zero on the rest.
> **These criteria are computed, not judged by people; the human study has not been run.**
> Three of the four hold for the artifact by construction; the chart shows what a reason code lacks.
> On the right is my own qualitative reading of related work, labelled as such.

## Slide 19 — From the Phase-1 ESA to today (0:30)

> At the Phase-1 review I committed to six items. Five are done: the enlarged region, the drift detector,
> multi-agent flows as provenance, cryptographic verifiability, and the second use case.
> **The sixth is not done: the user-study protocol is fixed in advance, in Appendix E of the report, but the study
> has not been run.**
> No panel remarks were recorded from the earlier reviews, so this slide tracks my own commitments.

## Slide 20 — Limitations (0:35)

> The limits, plainly. Escalation is never zero, and it depends on what customers ask: on the public datasets, 13 to
> 28 percent of mixed-feature contests and 25 to 48 percent of self-interested ones go to a human. Not every
> rejection gets an artifact: on the slice, 39 of 400 applications were refused to a human. Soundness needs a
> monotone-constrained or tree model. Contests are simulated; evidence is declared, not verified.
> **Three things were not done: the user study, any deployment in a bank, and the sustained load run.**

## Slide 21 — Publication status and future work (0:25)

> On publication I will be exact. The manuscript is complete, in Springer format, thirteen pages. It is not
> submitted, and I claim no acceptance.
> **What I can show today is a finished manuscript, not a publication proof.**
> Future work follows the limits: run the expert-panel study, pilot in a bank sandbox, and mechanise the proof at
> floating-point level.

## Slide 22 — Conclusion (0:30)

> Credit decisions are automated; contesting them is not. RegContest supplies the means: a
> signed artifact with every automated decision, a runtime that re-decides where the answer is provable, and a human
> everywhere else. **Sound and model-free where it decides; escalation where it cannot.**
> The user study, deployment and the sustained load run remain open. Thank you. I welcome your questions.

## Slide 23 — References (0:00)

Not presented. Leave it on screen during questions. The appendix (Slides 24 onwards) holds one backup picture per demo
step (Slides 25–36; Slide 24+n shows step n), the theorems in full (Slide 37), the RBI grievance-redressal mapping
(Slide 38), the reproduce-and-run slide (Slide 39) and the provenance of every number (Slides 40 onwards).

---

## If time is cut

### The 12-minute version

Keep the story, drop the survey and the engineering detail.

| Part | Keep | Time |
|---|---|---|
| Slides | 1, 3, 7, 9, 10, 11, 15 as written | 4:35 |
| Demo | Steps 1, 2, 3, 6, 10, 12 (see "Three-minute express path" in DEMO_PLAN.md; step 6 performs step 5 itself): 3:15 of cue lines and 0:15 for the three clicks in the rail | 3:30 |
| Code | `redecision.py` only: the imports and the last return | 0:40 |
| Slides | 16, 20, 22 as written | 1:55 |
| Slack | for window switches | 1:20 |

The five rows add up to 12:00. Skip Slides 2, 4, 5, 6, 8, 12, 13, 14, 17, 18, 19 and 21. If the panel asks about any
of them, go to the slide by number. One sentence replaces Slide 21 inside Slide 20: "The manuscript is complete but not
submitted; I claim no acceptance."

### The 5-minute version

1. Slide 1 as written (0:20).
2. Slide 7, the bold line and the three readers only (0:25).
3. Slide 9, the two bands and the bold line only (0:30).
4. Demo steps 2, 6 and 12 only (2:00): press Right-arrow twice to reach the decision, click step 6 in the rail and
   press Right-arrow, click step 12 and press Right-arrow. Say the three cue lines.
5. Slide 16, the two slice percentages and the bold line (0:35).
6. Slide 20, the bold line (0:15).
7. Slide 22, from the bold line to the end (0:20).

The seven items add up to 4:25; the rest of the five minutes is for the two window switches.

## If you only get 30 seconds

> RegContest makes an automated credit decision contestable from the moment it is made. With every automated
> decision the bank emits a signed artifact. A separate runtime answers a contest from that artifact alone: it never
> calls the model, it decides only where the answer is provable, and it escalates everything else to a human. On the
> vertical slice that cut escalation from 72.94 to 17.89 percent, and across four datasets no unsound automatic
> decision was observed in 309,600 tested evaluations. The user study and a bank deployment are not done.

---

## Things not to say, and what to say instead

| Do not say | Say instead | Why |
|---|---|---|
| "The model is invoked exactly once." | "The model is consulted only at decision time, and never at contest time." | At decision time it is called 30 times for Priya (1 score, 19 counterfactual probes, 10 certificate points). |
| "Every decision gets an artifact." | "Every automatic decision carries an artifact; where none can be built (39 of 400 on the slice) no automatic decision is released." | 39 of the 400 evaluated applications had no verified way back; the gate refused the artifact and a human decides. |
| "The region is 4x larger." | "Escalation fell from 72.94% to 17.89%", or "auto-decided went from 177 to 537 of 654." | The submitted Phase-2 deck said 4x; that is the fall in escalation (72.94 / 17.89 is about 4.1). The auto-decided set grew about three times. See Q&A 49. |
| "69–82% to 13–28% on random contestations." | "Mixed-feature contestations on German, HELOC and Taiwan: 69.2 / 75.3 / 82.3% with dominance certificates alone, 28.3 / 12.7 / 15.1% with box certificates." | That figure is the mixed-feature battery, dominance certificates against band-plus-box. The slice figure (72.94% to 17.89%) is a random battery. |
| "Escalation is 13 to 28 percent", on its own. | "13 to 28 percent of mixed-feature contests and 25 to 48 percent of self-interested ones, on the public datasets." | The report calls the self-interested battery the realistic case; it escalates more. See Q&A 35. |
| "Zero unsound decisions", on its own. | "No unsound automatic decision was observed in 309,600 tested evaluations; beyond that the theorem holds under its assumptions." | An observation is not a proof over all inputs. |
| "Artifact overhead is 87 ms" without the base, or "22 ms" without the base. | "87.43 ms p95 on the vertical slice; 22.0 ms in the Phase-2 code base, on synthetic applications, where the counterfactual search is batched and pre-screened." | Two code bases, two real numbers. The 22.0 ms was not measured on the three public datasets. |
| "The counterfactual search was moved off the decision path." | "The search is still on the decision path; in the Phase-2 code base it is batched and pre-screened against the hard clauses." | That is what the report's Table 6.11 describes. |
| "Re-decision is fast because the model is not called." | "Re-decision needs no model access; a full re-run takes about the same time (1.01 ms against 0.83 ms)." | Speed is not the argument; the committed run shows the two medians. |
| "The contest path is sub-millisecond under load." | "0.83 ms median single process. Under 500 concurrent clients the contest median was about 1.08 s." | The load test measured 1079.2 ms. |
| "It was load tested for 30 minutes." | "The sustained thirty-minute run was not executed." | Only the 25-client and 500-client runs exist. |
| "It uses DiCE, OPA and MLflow." | "Those are the production design target. The slice uses its own counterfactual search, a declarative policy bundle and a pinned model file." | They do not run in the slice. |
| "Zero-knowledge is future work." or "Zero-knowledge is in the report." | "A zero-knowledge dominance proof exists in the reference implementation: roughly half a second to a second each to prove and to verify. The report and the paper, which cover the four-dataset harness, do not include it." | Added to the slice in August 2026 (PHASE2_V2.md); the report says "designed, not built". |
| "The proof is verified in Lean." | "The idealised integer box-soundness theorem is machine-checked in Lean 4. The floating-point implementation uses conservative outward rounding and is checked empirically." | The Lean proof does not verify the Python code. |
| "The demo shows box certificates." | "The demo runs the vertical slice, which uses score certificates. Box certificates are in the Phase-2 four-dataset evaluation; see the submitted Phase-2 notebook, section 1.3." | The slice has no box-certificate code. |
| "The demo artifact is leakage-minimal." | "The leakage-minimal band artifact is in the Phase-2 harness; the demo artifact carries raw scores and the cutoffs." | The slice has no band certificates. See Q&A 51. |
| "RBI section 6 requires ..." or "clause 6.5 says ..." | "I map five grievance-redressal obligations, as I read RBI's rules; the labels 6.1 to 6.5 are mine." | Paragraph 6 of the 2022 Guidelines has two sub-paragraphs and was replaced by the 2025 Directions. See Q&A 54. |
| "Compliant" or "discharged." | "Mapped to an artifact field; mechanical satisfiability, not regulatory approval." | The mapping is this project's own reading; it is not a regulatory approval. |
| "The right to contest exists in law." | "Regulation requires a grievance channel, an explanation and a notice of reasons; none prescribes a mechanism." | Article 86 is a right to an explanation and Article 14 a duty of human oversight; neither is a right to contest. |
| "The RBI caps FOIR at 50%." | "The 0.50 cap is the fictional bank's internal policy." | Clause internal.credit.4.2.1; the RBI label in the slice is a placeholder. See Q&A 55. |
| "Real Kaggle data." | "The public Kaggle loan-approval set; two of the five features are synthesised." | Existing EMI and tenure are not in the Kaggle file. The result is the gap between models, not the level. |
| "Trained and evaluated on 8,000 applications." | "The model is trained on 8,000 synthetic applications; the slice evaluation draws 400 fresh ones." | The 361 artifacts and 654 contestations come from the 400. |
| "The factors are SHAP values." | "Indicative factors from the slice's analytic scorer." | They are not an attribution of the tree ensemble, and nothing in the re-decision uses them. See Q&A 59. |
| "The new artifact supersedes the old one." | "A new signed artifact is issued; the old one is not revoked in this demo." | Nothing links the two artifacts; the old one still verifies. |
| "The paper is submitted / under review / accepted." | "The manuscript is complete in Springer format, thirteen pages, and not yet submitted." | No submission has been made. |
| "Users preferred it" or "officers found it useful." | "Recourse quality was computed mechanically. The protocol is fixed in advance in Appendix E of the report; it is not lodged with an external registry, and the study has not been run." | No human data exists. |
| "The study is pre-registered", on its own. | "The protocol is fixed in advance in the report, Appendix E, not with an external registry." | "Pre-registered" suggests an external registry. |
| "Deployed at a bank" or "tested on real customers." | "The bank is fictional and the applicants are synthetic. Three public credit datasets were used in Phase 2." | No deployment exists. |
| "The panel suggested ..." | "No panel remarks were recorded; the slide tracks my own Phase-1 commitments." | None are on record. |
| "RegContest for Agentic Banking Decisions." | "RegContest: Contestability-by-Construction for Regulated Banking AI." | The old title was retired. |
| "Dr. Dwedi." | "Dr. Pulkit Dwivedi." | Correct spelling of the guide's name. |
| "Sudjianto et al." or "Toni et al." | "Szpruch and colleagues"; "De Toni and colleagues." | First authors. |
| "HELOC has 10,459 rows" as the evaluated population. | "The HELOC figures describe the 7,087 retained rows; 3,372 rows with special codes were excluded." | The exclusion is disclosed in the report. |
| "The evidence is verified." | "Evidence is declared, not verified, in this project." | Document verification is out of scope. |
