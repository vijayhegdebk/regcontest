# RegContest final review — question and answer preparation

Whole-project viva: Phase 1 (January – June 2026) and Phase 2 (May – October 2026).
Companion to [`FINAL_PRESENTATION_SCRIPT.md`](FINAL_PRESENTATION_SCRIPT.md) and [`../demo/DEMO_PLAN.md`](../demo/DEMO_PLAN.md).
Slide numbers are those of `deck/slide_index.json`; every figure is in `deck/numbers.json` or is a live value of the demo.

How to answer: the short answer first, in one sentence; then the reason; then point to a slide, a demo screen or a file.
If the true answer is "no" or "not done", say that word first. The five hardest questions are marked **[HARD]** and have
a fuller answer.

Two labels are used throughout. **Vertical slice** means `regcontest-vertical-slice/`, the reference implementation on
synthetic Indian retail applicants, which the live demo runs. **Four-dataset battery** means the Phase-2 evaluation on
UCI German Credit, FICO HELOC, UCI Taiwan Default and a disclosed synthetic condition. Say which one a number comes from.

## Contents

- A. Novelty and positioning (1–5)
- B. Theory and soundness (6–11)
- C. Model and data (12–16)
- D. Engineering and performance (17–21)
- E. Regulation (22–25)
- F. The demo (26–31)
- G. Limitations and honesty (32–35)
- H. Publication, process and report format (36–39)
- I. "Why not X?" (40–45)
- J. Provenance (46)
- Code walkthrough route (five files, two minutes)
- Numbers to have in your head

---

## A. Novelty and positioning

**1. What is new here, in one sentence?**
A decision-time mechanism for contestability: every automated credit decision co-emits a signed artifact, and a separate
runtime re-decides a contest from that artifact without the model, deciding only where the answer is provable and
escalating otherwise. The related work either governs the bank's own agents or states what contestability requires;
neither gives the customer a mechanism at decision time.
Point to: Slide 5 — Literature survey and the research gap; Slide 7 — The idea: the contestability artifact.

**2. [HARD] Is this not just DiCE plus a digital signature?**
No. A counterfactual is one point; it tells the customer nothing about any other change, and a signature only proves the
point was not altered. The contribution is what turns points into a region with a guarantee: the re-decision runtime, the
two theorems (inside the region the runtime equals the full pipeline; outside it the runtime always escalates), and in
Phase 2 the score and box certificates that enlarge that region. The evidence that this is the part that matters is in my
own results: with counterfactual witnesses alone, Phase 1 escalated 72.94% of 654 contestations on the vertical slice;
with certificates it is 17.89%, with no unsound automatic decision in either mode. In addition, each counterfactual is
verified against the model at decision time, bound to policy clauses and RBI section 6 obligations behind two refusal
gates, and guarded against drift, none of which a counterfactual generator does. The slice does not even use DiCE; it
has its own counterfactual search, and DiCE appears only as a production design target.
Point to: Slide 10 — Why model-free re-decision is sound; Slide 11 — Phase 2: enlarging the provable region; demo step 6
(the number line); `regcontest-vertical-slice/regcontest/redecision.py` `redecide()`.

**3. How is this different from the bank-side governance frameworks (Szpruch et al., MI9, Policy Cards)?**
Those govern the bank's own agents at run time: what an agent may do, and how it is monitored. They are on the bank's
side of the counter, and the affected customer receives nothing to act with. RegContest is complementary: it sits at the
decision boundary and produces a per-decision record for the customer, the officer and the auditor. The comparison table
on the slide is my own qualitative reading and is labelled so.
Point to: Slide 5; Slide 18 — Comparison with existing systems.

**4. What do you add to the contestability literature (Moreira et al., Leofante et al.)?**
They set out what a contestable system needs and argue for computational argumentation, but they stop at requirements and
frameworks. I add a concrete mechanism that runs at decision time, with a soundness result and measured behaviour.
I do not claim to satisfy every requirement they list; I claim a working mechanism for one product under stated
assumptions.
Point to: Slide 5; Slide 6 — Objectives and contributions.

**5. What is research here, and what is engineering?**
The research is the by-construction artifact, the soundness of the re-decidable region as two theorems, and the
certificates that enlarge the region, with the evaluation on four datasets. XGBoost, Ed25519 signatures, SHA-256 Merkle
trees and FastAPI are reused engineering, and the slide says so.
Point to: Slide 6; Slide 14 — Technologies used.

## B. Theory and soundness

**6. State the two theorems.**
Theorem 1, soundness: for a contest inside the re-decidable region, the runtime's automatic decision equals what the full
pipeline would decide on the contested inputs. Theorem 2, escalation completeness: for a contest outside the region, the
runtime always escalates and never emits an automatic decision. Together: correctly, or not at all. They hold under four
assumptions: the artifact records every input; hard policy clauses are monotone thresholds; the scorer is monotone on the
declared features; the decision rule is monotone in the score.
Point to: Slide 10; Slide 31 — Theorems in full; Slide 8 — Design approach, constraints, assumptions.

**7. [HARD] You observed zero unsound decisions in 309,600 evaluations. Is that a proof?**
No, and I do not present it as one. There are three layers and each has a limit. First, the theorem: it guarantees
soundness for all inputs, but only under the four assumptions. Second, the machine-checked proof: the box-soundness
theorem is checked in Lean 4 in an idealised integer form; it does not verify the Python implementation, whose
floating-point arithmetic is handled by conservative outward rounding. Third, the experiment: no unsound automatic
decision was observed in 309,600 tested evaluations over 10 seeds; for a single battery of 1,800 the Wilson 95% upper
bound on the unsound rate is 0.213%, so zero observed does not mean zero possible. The experiment tests the
implementation; the theorem covers the inputs the experiment did not reach. Neither replaces the other.
Point to: Slide 16 — Results: soundness and region; Slide 20 — Limitations; Slide 31.

**8. What happens if an assumption fails, for example the model is not really monotone?**
Then a dominance bound could be wrong and an automatic decision could be unsound; the guarantee is conditional and I say
so. Three things limit the risk: monotonicity is enforced by XGBoost's monotone constraints at training and checked on
the trained ensembles in the battery; a change of model or policy makes old artifacts stale, so they escalate; and box
certificates do not need the scorer to be monotone on the changed feature at all. A feature that is not declared
monotone is simply outside the region, and the runtime escalates.
Point to: Slide 8; demo step 9 (drift); `regcontest/redecision.py` lines 85–89 (region test).

**9. What do box certificates add, and why do they not need monotonicity?**
A score certificate bounds the score by comparing the contested position with points the model already scored, which
needs monotonicity. A box certificate works on the tree ensemble itself: for a box of feature values it computes, per
tree, the lowest and highest leaf value reachable, and sums them into an exact interval for the score. So the changed
feature need not be monotone. In the four-dataset battery, about half or more of the mixed-feature contestations touch a
non-monotone feature (49.6%, 56.3% and 69.8% on German, HELOC and Taiwan), which is why escalation fell from 69.2 / 75.3 /
82.3% to 28.3 / 12.7 / 15.1%. Box certificates are in the Phase-2 evaluation harness, not in the vertical slice that the
demo runs.
Point to: Slide 11; Slide 16.

**10. What exactly is proved in Lean 4?**
The idealised, integer and order-theoretic form of the box-soundness theorem. It is not a verification of the Python
code and not a proof about float64 arithmetic. The deployed accumulator uses conservative outward rounding, and that part
is checked empirically.
Point to: Slide 16; Slide 21 — Publication status and future work (mechanising the floating-point level is future work).

**11. Why can escalation never be zero?**
Because the runtime is only allowed to decide what it can prove. Bounds can straddle a cutoff, a contest can touch a
feature outside the region, and an artifact can be stale; in each case the honest answer is "ask the full pipeline and a
human". Driving escalation to zero would mean guessing, which is exactly what Theorem 2 forbids.
Point to: demo step 7 (the bar crossing both cutoffs); Slide 20.

## C. Model and data

**12. Why monotone-constrained XGBoost, and what does the constraint cost?**
Monotonicity is what makes dominance a proof, and it matches credit policy: more income or a better bureau score should
not hurt. The cost is measured: on the real Kaggle loan-approval data the unconstrained XGBoost reaches an AUC of 0.993
and the monotone model 0.957, about 3.6 AUC points. On the three public datasets the monotone model's AUC is between
0.736 and 0.797. I chose provability over the last points of accuracy and I state the price.
Point to: Slide 13 — Data and model.

**13. Why synthetic data? Does the evaluation mean anything?**
I had no access to a bank's application data, so the vertical slice uses 8,000 disclosed synthetic Indian retail
applications, checked for fidelity against a real Kaggle loan-approval set of 4,269 rows. Results on the slice are
evidence about the mechanism, not about any population. That is why Phase 2 added three public credit datasets. Real
bank data and a pilot remain future work.
Point to: Slide 13; Slide 20.

**14. You dropped a third of HELOC. Why?**
Of 10,459 rows, 3,372 (32.24%) carry special codes instead of values, and I excluded them rather than impute. Every HELOC
figure describes the 7,087 retained rows, and the report discloses the exclusion.
Point to: Slide 13.

**15. Where do the contestations come from? Are they real?**
No. They are simulated: seeded perturbations of rejected applications, in batteries, with 1,200 mixed-feature
contestations per dataset. The underlying data is real for three datasets, but the contest behaviour is not; how real
customers contest is unknown to me. That is listed as a limitation.
Point to: Slide 20; Slide 16.

**16. Would this work for a neural network?**
Not as it stands. Dominance needs a scorer that is monotone on the declared features, and box certificates are specific
to tree ensembles. Going beyond tree models is future work; I do not claim it.
Point to: Slide 8; Slide 21.

## D. Engineering and performance

**17. Why do you quote two different overhead figures, 87.43 ms and 22.0 ms?**
They are two code bases and both are real. On the vertical slice the artifact adds 87.43 ms at the 95th percentile to a
decision, most of it the counterfactual search (median 53.98 ms where it runs); the model alone is 1.30 ms at p95. In the
four-dataset harness the counterfactual witness search is moved off the decision path, and the overhead is 22.0 ms, the
median over 5 timing runs. I name the base each time.
Point to: Slide 17 — Performance evaluation.

**18. Is it production ready? What did the load test show?**
No. One machine, one uvicorn host: with 25 concurrent clients, 175.9 requests per second, no errors, contest median
9.3 ms. With 500 clients, 122.5 requests per second, decide p95 3.79 s, contest median about 1.08 s, and 120 errors out
of 7,321 requests. So the sub-millisecond re-decision is a single-process figure, not a figure under load, and the
sustained thirty-minute run was not executed.
Point to: Slide 17; Slide 20.

**19. How is the implementation tested?**
The reference implementation has 75 passing tests in four files: soundness of automatic decisions against the full
pipeline, the assembler's refusal gates, the Phase-2 features, and the second-version additions including the
zero-knowledge proof. Separately, the evaluation compares the runtime with the full pipeline inside the region: 453
agreements out of 453 on the vertical slice.
Point to: Slide 14; `regcontest-vertical-slice/tests/` (`test_soundness.py`, `test_assembler.py`, `test_phase2.py`,
`test_v2.py`); Slide 33 — Reproduce and run.

**20. Who holds the signing key, and what if it leaks?**
The bank signs. In the slice the Ed25519 key is a local file, which is adequate for a reference implementation and not
for production. Key custody in a hardware module, rotation and a write-once artifact store are part of the production
design target and are not built. If a key leaked, artifacts could be forged until rotation; the mechanism does not solve
key management.
Point to: Slide 14 (right-hand column); `regcontest/signing.py`.

**21. Your slides mention OPA, DiCE and MLflow. Are they in the system?**
No. They are the production design target and the slide labels them so. The running slice uses its own counterfactual
search, a declarative policy bundle and a pinned model file.
Point to: Slide 14.

## E. Regulation

**22. What does RBI section 6 require, and how is it "enforced in code"?**
I map section 6 of the Digital Lending Guidelines to five obligations that an artifact must cover, and the assembler
refuses to emit an artifact whose mapping is incomplete: it raises, and no partial artifact is released. By design such a
case goes to manual review; in the reference implementation the service answers "artifact refused". In the committed
evaluation, 361 of 361 artifacts were fully covered. The auditor's check in the demo recomputes this from the
artifact alone.
Point to: Slide 32 — RBI Digital Lending section 6 mapping; demo step 10 (5 of 5);
`regcontest/assembler.py` `generate_artifact()` line 48; `regcontest/regulation.py` `assert_coverage()`.

**23. Does using RegContest make a bank compliant?**
No. It is a mechanism that makes specific obligations checkable per decision, under my reading of the guideline. It has
not been reviewed by a regulator or a bank's compliance function, and I give no legal opinion.
Point to: Slide 20.

**24. Why do you cite the EU AI Act and the FCRA if the implementation is Indian?**
For motivation: Article 14 concerns human oversight and Article 86 the right to an explanation of an individual
decision, and the FCRA is the origin of adverse-action notices. They show the same gap between a right and a mechanism in
other jurisdictions. Only RBI section 6 is implemented; the others are not mapped in code.
Point to: Slide 3 — Decided in seconds, contested in days.

**25. The artifact contains the customer's financial data. What about privacy?**
The full artifact goes to the customer and stays with the bank. For a third party there are two tools. Selective
disclosure reveals one field with a Merkle proof against the signed root and nothing else. The zero-knowledge dominance
proof shows that a contest dominates a certificate without revealing the contested values; it costs 0.5 to 0.9 s to prove
and 0.7 to 1.3 s to verify, with a proof of about 135 KiB, against 0.83 ms for the plain re-decision.
Point to: Slide 12 — Phase 2: trust and generality; demo step 11; Auditor tab, zero-knowledge section;
`regcontest/merkle.py`, `regcontest/zkp.py`.

## F. The demo

**26. Is this demo mocked?**
No. The page calls a local server that mounts the unmodified reference implementation, and every value on screen is
returned by it in that moment; I can type an input you choose. What is not real is stated on screen: the bank is
fictional, the applicants are synthetic, and evidence is declared, not verified. The offline file is different: it is a
replay of a recorded run and carries a REPLAY badge.
Point to: the console window of `start_demo.bat`; "Examiner what-ifs" in `demo/DEMO_PLAN.md`;
`RegContest-Final-Review/demo/server/demo_server.py`.

**27. Show me the code behind what I just saw.**
The re-decision is `redecide()` in `regcontest-vertical-slice/regcontest/redecision.py`: the imports at lines 26–34
contain no model, the checks run in the order shown on screen, and the function ends in an escalation. The decision-time
side is `generate_artifact()` in `assembler.py`, with the two refusal gates at lines 40–41 and 48.
Point to: "Code walkthrough route" at the end of this document.

**28. Why is the model called 30 times at decision time? I thought it was called once.**
It is consulted only at decision time, not only once. For Priya: 1 call to score the application, 19 to verify
counterfactual candidates against the model, and 10 to score the certificate points. That is the design: pay at decision
time so that the contest needs no model. An approved application such as Arjun's takes 1 call, because an approval needs
no counterfactuals or certificates.
Point to: demo step 2 (the per-stage call badges); Slide 9 — Architecture: Phase 1 + Phase 2.

**29. What stops a customer lying about the evidence?**
Nothing in this project. Evidence is declared, not verified, and the screen says so. The re-decision is conditional: if
the claimed values are true, this is the decision. In a bank, document verification would come before the re-decision is
honoured; building that is future work.
Point to: demo step 5; Slide 20.

**30. What exactly did the officer's re-assessment do?**
It ran the full pipeline on the contested values, and that path does call the model: the score was 0.895, above the
approval cutoff of 0.50, so the decision was approved. A new signed artifact was issued that supersedes the old one, and
the officer recorded the decision. That model call is counted separately, under "at officer review" in the top bar; the
contest counter stays at 0.
Point to: demo step 8; `POST /demo/api/reassess` in `demo/server/demo_server.py`.

**31. What if the server dies now?**
I restart it with one double-click; issued artifacts are held in memory, so the story begins again from step 1. If it
does not come back, I have a single-file offline replay of a recorded run, a screencast, and six backup slides with a
picture of every step.
Point to: "The fallback ladder" in `demo/DEMO_PLAN.md`; Slides 25–30.

## G. Limitations and honesty

**32. [HARD] What is the weakest part of this work?**
External validity. Three things I have not shown: that real customers' contestations fall inside the provable region as
often as my simulated ones do; that loan officers and customers actually find the artifact more useful than today's
notice, because the human study is pre-registered but not run; and that the system behaves in a bank's environment,
because there is no deployment and the sustained load run was not executed. What I have shown is narrower and, I
believe, solid: the mechanism is sound under stated assumptions, it is implemented, and on four datasets it decides a
large share of simulated contests without the model and without an observed unsound decision. The second weakness is
scope: it needs a monotone-constrained or tree model.
Point to: Slide 20; Slide 19 — From the Phase-1 ESA to today.

**33. Why was the user study not run?**
It was not conducted within the project period: no assessor sessions have been held and there is no human data. Rather
than run a small convenience study and present it as evidence, I pre-registered the protocol: 8 to 12 banking-domain
assessors, 10 synthetic rejection vignettes, within-subject, blinded, rating actionability, specificity, fairness and
confidence. The mechanical half of recourse quality was run: 431 artifact recourse items against 432 reason-code items.
Point to: Slide 18; Slide 19; `RegContest-Phase2/e7_user_study_protocol.md`.

**34. Slide 3 says "contested in days". Where does that come from?**
It is illustrative wording for a manual grievance loop, not a measurement of any bank, and I say so when I present the
slide. I have no measured grievance-handling time and I do not claim one.
Point to: Slide 3.

**35. [HARD] Between 12.7% and 28.3% of contests still go to a human. Is that useful to a bank?**
I think so, with a caveat. Today a contest is handled by a person, with no decision-time record to start from. With the
mechanism, on the three public datasets, 12.7 to 28.3% of mixed-feature contestations escalate and the rest are decided
automatically, with no unsound automatic decision observed; and an escalated case arrives with the reason and the proven
bounds attached, as you saw in step 7. The caveat is that those percentages come from simulated contest distributions.
Whether real contests look like them is not known, so I present the figure as what the mechanism can do, not as a
forecast of a bank's workload. I also would not want it to be zero: the remaining cases are those where a human should
decide.
Point to: Slide 16; Slide 20; demo steps 7 and 8.

## H. Publication, process and report format

**36. [HARD] The guidelines ask for publication proof. Where is it?**
I do not have one, and the slide says so. The manuscript is complete, in Springer format, thirteen pages, and it has not
been submitted; I claim no submission and no acceptance. Earlier in Phase 2 I named FAccT, AIES and an ICAIF workshop
track as intended venues; none is chosen. What I can show today is the finished manuscript and its source.
Point to: Slide 21; `RegContest-Phase2-ESA-Submission/overleaf-journal-paper-v2/`.

**37. What changed between Phase 1 and Phase 2, and were there panel remarks?**
Phase 1 delivered the mechanism, the theorems and the vertical slice, with an honest gap: most contests escalated.
At the Phase-1 review I committed to six items. Five are done: the enlarged region, the drift detector, multi-agent flows
scoped as provenance, cryptographic verifiability, and the second use case. The sixth, the user study, has a
pre-registered protocol but was not run. No panel remarks were recorded from the earlier reviews, so the slide tracks my
own commitments.
Point to: Slide 19; `RegContest-Phase2/PHASE2.md`, `RegContest-Phase2/PHASE2_V2.md`.

**38. Why does every page of the report carry a border frame?**
It is the department's print format, following the reference reports: a single rule set in from the page edge on all four
sides, on every page including the title page. The LaTeX and Word versions of the report both carry it.
Point to: the Phase-2 final report, any page.

**39. Is the table of contents hyperlinked, and how does a reader get from a citation to the reference?**
Yes. The entries in the table of contents, the list of figures and the list of tables link to their sections, and the
PDF has bookmarks. In-text citation numbers link to their entries in the bibliography, so a reader can go from a claim to
its source in one click.
Point to: the Phase-2 final report PDF, contents page; Slide 23 — References.

## I. "Why not X?"

**40. Why not DiCE alone?**
DiCE gives counterfactuals after the fact. They are not verified, signed or bound to policy at decision time; they say
nothing about any other change the customer might make; and, as De Toni and colleagues show, recourse can expire.
RegContest adds the guarantee and the runtime. See question 2.
Point to: Slide 5; Slide 11.

**41. Why not SHAP or LIME?**
They attribute a score to features. That explains, but it does not tell the customer what change flips the decision, and
it cannot re-decide anything. The artifact does carry the top contributions, as information for the reader; the
mechanism rests on counterfactuals and certificates.
Point to: Slide 8; demo step 3.

**42. Why not simply re-run the model on appeal?**
It needs the model and the whole pipeline at contest time, the model may have changed since the decision, and a third
party cannot audit the answer. Speed is not my argument: on the slice a full re-run has a median of 1.01 ms against
0.83 ms for the re-decision. The argument is that the re-decision is independent of the model and verifiable from a
signed record. And re-running is exactly what the officer does for escalated cases.
Point to: Slide 8; Slide 17; demo step 8.

**43. Why not let a language model write the explanation?**
A generated explanation is fluent but carries no guarantee that it is faithful to the decision, and it cannot re-decide a
contest soundly. A language model could be a presentation layer over the artifact; it cannot replace the artifact.
Point to: Slide 8.

**44. Why not a blockchain?**
The need is integrity and third-party verifiability of one bank's records, not consensus among parties who distrust each
other. A signature and a signed Merkle root give that. A write-once store is in the production design target.
Point to: Slide 12; demo steps 10 and 11.

**45. Why not ZK-SNARKs for the zero-knowledge proof?**
The statement is simple, dominance on each feature, which is a set of range proofs. Pedersen commitments with
sigma-protocol range proofs need no trusted setup and the code is short enough to audit; it is written in pure Python.
The price is size and time: about 135 KiB and 0.5 to 0.9 s to prove. A SNARK would give smaller proofs at the cost of a
circuit toolchain; I did not build that.
Point to: Slide 12; `regcontest/zkp.py` `prove_dominance()` and `verify_dominance()`.

## J. Provenance

**46. Your Phase-2 bundle carries PROVENANCE.md and hashes.json. Do they still match the result files?**
Not for one file, and I prefer to say so myself. The bundle's hash record was written on 25 August 2026, from a working
tree that PROVENANCE.md itself marks as not clean. `experiments/results.json`, the file behind the four-dataset figures,
was changed after that record was written, so its size and digest differ from the record. The figures did not move: what
I present is read from the committed file and is what the Phase-2 report prints, 309,600 tested evaluations with no
unsound automatic decision, and mixed-feature escalation of 69.2 / 75.3 / 82.3% falling to 28.3 / 12.7 / 15.1%. The deck's
`numbers.json` records the SHA-256 of every file it read, so today's figures are pinned to today's files. The submitted
bundle is unchanged.
Point to: Slides 34–40 (where every number comes from); `RegContest-Final-Review/deck/numbers.json`, field
`source_files`; `RegContest-Phase2-ESA-Submission/PROVENANCE.md`.
Before the review: look up in your own git history when `ieee/experiments/results.json` was last regenerated, so that
you can give the date if asked.

---

## Code walkthrough route (five files, two minutes)

The guidelines ask for a code walkthrough. The ninety-second version in the presentation uses files 1 and 3 only. If the
panel asks for more, open the five in this order. All paths are under `regcontest-vertical-slice/` (read-only).

| # | File and place | What to show | Say | Time |
|---|---|---|---|---|
| 1 | `regcontest/redecision.py`, lines 26–34, then `redecide()` from line 56 | No model import. The numbered checks: 68 integrity, 73 drift guard, 85 region, 97 policy, 103 bounds. The escalate returns at 126 and 139 | "This module cannot call the model. It decides in this order, and it ends in an escalation." | 0:35 |
| 2 | `regcontest/certificates.py`, `score_bounds()` at line 83 | How certificates that the contested point dominates give a lower bound, and those that dominate it give an upper bound | "This is the whole of the proof step: comparisons against points the model scored at decision time." | 0:25 |
| 3 | `regcontest/assembler.py`, `generate_artifact()` at line 33 | Gate 1 at lines 40–41, gate 2 at line 48; the calls at 43–45 that build counterfactuals, the appeal path and the certificates, with the model passed in | "Decision time is the only place the model is passed in. Two gates refuse an incomplete artifact." | 0:25 |
| 4 | `regcontest/drift.py`, `check()` at line 37 | The comparison of the artifact's policy bundle, clause thresholds and model with the current deployment | "This is why the replay was refused after the policy change." | 0:15 |
| 5 | `tests/test_soundness.py`, then a terminal: `pytest -q` | The soundness tests; the run ends with 75 passed | "The claim on the slide is a test you can run." | 0:20 |

If asked whether the demo is real, add `RegContest-Final-Review/demo/server/demo_server.py`: it imports the slice and
adds only the endpoints the page needs.

## Numbers to have in your head

| What | Value | Evidence base |
|---|---|---|
| Escalation, Phase 1 to Phase 2 | 72.94% to 17.89% of 654 contestations (auto-decided 177 to 537) | Vertical slice |
| Mixed-feature escalation, German / HELOC / Taiwan | 69.2 / 75.3 / 82.3% to 28.3 / 12.7 / 15.1% | Four-dataset battery |
| Unsound automatic decisions observed | 0 in 309,600 tested evaluations, 10 seeds | Four-dataset battery |
| Agreement with the full pipeline inside the region | 453 of 453 | Vertical slice |
| Artifact overhead at decision time, p95 | 87.43 ms (slice); 22.0 ms (four-dataset harness) | Two code bases |
| Re-decision latency | 0.83 ms median, 0.99 ms p95, single process | Vertical slice |
| Load, 500 clients | 122.5 requests/s; decide p95 3.79 s; 120 errors of 7,321 | Load test, one machine |
| Drift ablation, guard off | 55 unsound of 2,891 automatic replays; guard on: every stale replay escalated | Four-dataset battery |
| Recourse quality | Artifact 100% on four criteria; baseline 71.5% actionable, 0% on the other three | Vertical slice |
| Cost of monotonicity | AUC 0.993 unconstrained, 0.957 monotone, about 3.6 points | Real Kaggle data, 4,269 rows |
| Zero-knowledge proof | 0.5–0.9 s prove, 0.7–1.3 s verify, about 135 KiB | Vertical slice |
| Tests | 75 pass | Vertical slice |
| Demo, Priya | Score 0.142; 30 model calls at decision; 0 at contest; bound 0.525 | Live |
