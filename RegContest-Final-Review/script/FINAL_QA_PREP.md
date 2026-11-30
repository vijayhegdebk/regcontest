# RegContest final review — question and answer preparation

Whole-project viva: Phase 1 (January – June 2026) and Phase 2 (May – October 2026).
Companion to [`FINAL_PRESENTATION_SCRIPT.md`](FINAL_PRESENTATION_SCRIPT.md) and [`../demo/DEMO_PLAN.md`](../demo/DEMO_PLAN.md).
Slide numbers are those of `deck/slide_index.json`. Every figure of the vertical slice and the four-dataset battery is in
`deck/numbers.json` or is a live value of the demo; figures quoted from the Phase-2 report, the submitted notebook or the
git history (for example 58.9 and 85.8 ms, 0.73 ms, 34 and 42 tests, Appendix E, the file sizes in question 46) name
their source in the answer.

How to answer: the short answer first, in one sentence; then the reason; then point to a slide, a demo screen or a file.
If the true answer is "no" or "not done", say that word first. The seven hardest questions are marked **[HARD]** and have
a fuller answer. Lines that begin **You must fill this in:** hold facts only you can know (questions 36, 47, 52, 54, 56
and 57). Fill them in before the review.

Two labels are used throughout. **Vertical slice** means `regcontest-vertical-slice/`, the reference implementation on
synthetic Indian retail applicants, which the live demo runs. **Four-dataset battery** means the Phase-2 evaluation on
UCI German Credit, FICO HELOC, UCI Taiwan Default and a disclosed synthetic condition. Say which one a number comes from.
The demo and the code walkthrough run the vertical slice; box and band certificates and the four-dataset figures belong to
the Phase-2 harness, whose code is in the submitted Phase-2 notebook
(`RegContest-Phase2-ESA-Submission/PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb`).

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
- K. Differences from the submitted Phase-2 deck and report (47–53)
- L. Regulation, again (54–55)
- M. Base paper and process (56–57)
- N. Data, model and demo, again (58–61)
- Code walkthrough route (six files, two and a half minutes)
- Numbers to have in your head

---

## A. Novelty and positioning

**1. What is new here, in one sentence?**
A decision-time mechanism for contestability: every automated credit decision co-emits a signed artifact, and a separate
runtime re-decides a contest from that artifact without the model, deciding only where the answer is provable and
escalating otherwise. The related work either governs the bank's own agents or states what contestability requires;
neither gives the customer a mechanism at decision time. One qualification: where a complete artifact cannot be built, no
automatic decision is released and a human decides (question 58).
Point to: Slide 5 — Literature survey and the research gap; Slide 7 — The idea: the contestability artifact.

**2. [HARD] Is this not just DiCE plus a digital signature?**
No. A counterfactual is one point; it tells the customer nothing about any other change, and a signature only proves the
point was not altered. The contribution is what turns points into a region with a guarantee: the re-decision runtime, the
two theorems (inside the region the runtime equals the full pipeline; outside it the runtime always escalates), and in
Phase 2 the score and box certificates that enlarge that region. The evidence that this is the part that matters is in my
own results: with counterfactual witnesses alone, Phase 1 escalated 72.94% of 654 contestations on the vertical slice;
with certificates it is 17.89%, with no unsound automatic decision in either mode. In addition, each counterfactual is
verified against the model at decision time, bound to policy clauses and to five grievance-redressal obligations behind
two refusal gates, and guarded against drift, none of which a counterfactual generator does. The slice does not even use
DiCE; it has its own counterfactual search, and DiCE appears only as a production design target.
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
Point to: Slide 10; Slide 37 — Theorems in full; Slide 8 — Design approach, constraints, assumptions.

**7. [HARD] You observed zero unsound decisions in 309,600 evaluations. Is that a proof?**
No, and I do not present it as one. There are three layers and each has a limit. First, the theorem: it guarantees
soundness for all inputs, but only under the four assumptions. Second, the machine-checked proof: the box-soundness
theorem is checked in Lean 4 in an idealised integer form; it does not verify the Python implementation, whose
floating-point arithmetic is handled by conservative outward rounding. Third, the experiment: no unsound automatic
decision was observed in 309,600 tested evaluations over 10 seeds; for a single battery of 1,800 the Wilson 95% upper
bound on the unsound rate is 0.213%, so zero observed does not mean zero possible. The experiment tests the
implementation; the theorem covers the inputs the experiment did not reach. Neither replaces the other.
If asked what the 309,600 are: they count answers, not customers, in 1,200 cells over 10 seeds and 4 datasets. About 70%
are the certificate-budget sweep: the same contests re-answered under three placement arms at five budgets. Escalations
are counted and cannot be unsound, so the informative statement is zero unsound among the automatic answers, a little
over half of the total (about 168,500). Distinct simulated contests in the three main batteries: 4,800 per dataset.
Point to: Slide 16 — Results: soundness and region; Slide 20 — Limitations; Slide 37.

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
tree, the lowest and highest leaf value reachable, and sums them into a sound, conservative interval for the score: exact
per tree, not for the sum. So the changed feature need not be monotone. In the four-dataset battery, about half or more
of the mixed-feature contestations touch a non-monotone feature (49.6%, 56.2% and 69.8% on German, HELOC and Taiwan).
With dominance certificates only, 69.2 / 75.3 / 82.3% of mixed-feature contests escalate; with the band and box artifact,
28.3 / 12.7 / 15.1%. Box certificates are in the Phase-2 evaluation harness, not in the vertical slice the demo runs.
Point to: Slide 11; Slide 16; the submitted Phase-2 notebook
`RegContest-Phase2-ESA-Submission/PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb`, section 1.3, `boxbounds.py`.

**10. What exactly is proved in Lean 4?**
The idealised, integer and order-theoretic form of the box-soundness theorem. It is not a verification of the Python
code and not a proof about float64 arithmetic. The Python accumulator uses conservative outward rounding, and that part
is checked empirically. In the Phase-2 report this is Theorem 4.1, the only mechanised result; Theorems 4.3 to 4.6 are
proved on paper. The Lean file's own header calls it "Theorem 1 (Box Soundness)", which is not the deck's Theorem 1.
Point to: Slide 37 — Theorems in full; Slide 16; Slide 21 — Publication status and future work (mechanising the
floating-point level is future work).

**11. Why can escalation never be zero?**
Because the runtime is only allowed to decide what it can prove. Bounds can straddle a cutoff, a contest can touch a
feature outside the region, and an artifact can be stale; in each case the honest answer is "ask the full pipeline and a
human". Driving escalation to zero would mean guessing, which is exactly what Theorem 2 forbids.
Point to: demo step 7 (the bar crossing both cutoffs); Slide 20.

## C. Model and data

**12. Why monotone-constrained XGBoost, and what does the constraint cost?**
Monotonicity is what makes dominance a proof, and it matches credit policy: more income or a better bureau score should
not hurt. The cost is measured: on the public Kaggle loan-approval set the unconstrained XGBoost reaches an AUC of 0.993
and the monotone model 0.957, about 3.6 AUC points. In that set the label, income and CIBIL score come from the Kaggle
file; the requested EMI is derived at an assumed 12% rate; existing EMI and tenure are not in that file and were
synthesised. The set is dominated by the CIBIL score, so every model scores high; the result is the gap, not the level.
On the three public datasets the monotone model's AUC is between 0.736 and 0.797. I chose provability over the last
points of accuracy and I state the price.
Point to: Slide 13 — Data and model. For logistic regression see question 61.

**13. Why synthetic data? Does the evaluation mean anything?**
I had no access to a bank's application data, so the vertical slice uses disclosed synthetic Indian retail applications.
The 8,000 on the slide is the model's training draw: 6,400 to train and 1,600 held out. The slice's evaluation figures
come from 400 fresh applications (seed 11): 361 artifacts and 39 refused (question 58). The labels follow a disclosed
rule (question 60). The model comparison was repeated on the public Kaggle loan-approval set of 4,269 rows, mapped to the
slice's five features, with two of five features synthesised. Results on the slice are evidence about the mechanism, not
about any population. That is why Phase 2 added three public credit datasets. Real bank data and a pilot remain future
work.
Point to: Slide 13; Slide 20.

**14. You dropped a third of HELOC. Why?**
Of 10,459 rows, 3,372 (32.24%) carry special codes instead of values, and I excluded them rather than impute. Every HELOC
figure describes the 7,087 retained rows, and the report discloses the exclusion.
Point to: Slide 13.

**15. Where do the contestations come from? Are they real?**
No. They are simulated: seeded perturbations of rejected applications, in batteries, and each headline has its own
battery. The slice figure, 72.94% to 17.89%, is a random battery: one random monotone feature is rescaled. The deck's
four-dataset headline is the mixed battery, 1,200 contestations per dataset. The report also has a self-interested
battery, which it calls the realistic case, and it escalates more (see question 35). The underlying data is public for
three datasets, but the contest behaviour is simulated; how real customers contest is unknown to me. That is listed as a
limitation.
Point to: Slide 20; Slide 16.

**16. Would this work for a neural network?**
Not as it stands. Dominance needs a scorer that is monotone on the declared features, and box certificates are specific
to tree ensembles. Going beyond tree models is future work; I do not claim it.
Point to: Slide 8; Slide 21.

## D. Engineering and performance

**17. Why do you quote two different overhead figures, 87.43 ms and 22.0 ms?**
They are two code bases and both are real. On the vertical slice the artifact adds 87.43 ms at the 95th percentile to a
decision, most of it the counterfactual search (median 53.98 ms where it runs); the model alone is 1.30 ms at p95. The
slice I demonstrate is the unoptimised reference code. In the Phase-2 code base the witness search is still on the
decision path, but it is batched and pre-screened against the hard clauses: the search median fell from 58.9 to 7.5 ms
and the overhead p95 from 85.8 to 22.0 ms, median of five runs, measured on synthetic applications. That is Table 6.11 of
the report; the two "after" figures are in the committed timing file. I name the base each time.
Point to: Slide 17 — Performance evaluation; the Phase-2 report, section 6.11, Table 6.11.

**18. Is it production ready? What did the load test show?**
No. One machine: with 25 concurrent clients, 175.9 requests per second, no errors, contest median 9.3 ms. With 500
clients, on four uvicorn workers on one host, 122.5 requests per second, decide p95 3.79 s, contest median about 1.08 s,
and 120 errors out of 7,321 requests. So the sub-millisecond re-decision is a single-process figure, not a figure under
load, and the sustained thirty-minute run was not executed. The load test, the 22.0 ms timing and the card-limit run all
use synthetic applications in the Phase-2 code base, not the three public datasets.
Point to: Slide 17; Slide 20.

**19. How is the implementation tested?**
The reference implementation has 75 passing tests in four files: soundness of automatic decisions against the full
pipeline, the assembler's refusal gates, the Phase-2 features, and the second-version additions including the
zero-knowledge proof. Separately, the evaluation compares the runtime with the full pipeline inside the region: 453
agreements out of 453 on the vertical slice. On Windows there is no make; the command, run in
`regcontest-vertical-slice`, is `.venv\Scripts\python.exe -m pytest -q`. One file, `tests/test_v2.py`, holds 51 of the
75 and needs the package httpx. The report's 34 and the notebook's 42 belong to the other code base (question 47).
Point to: Slide 14; `regcontest-vertical-slice/tests/` (`test_soundness.py`, `test_assembler.py`, `test_phase2.py`,
`test_v2.py`); Slide 39 — Reproduce and run.

**20. Who holds the signing key, and what if it leaks?**
The bank signs. In the slice the Ed25519 key is a local file, which is adequate for a reference implementation and not
for production. Key custody in a hardware module, rotation and a write-once artifact store are part of the production
design target and are not built. If a key leaked, artifacts could be forged until rotation; the mechanism does not solve
key management.
Point to: Slide 14, right-hand column (the write-once store; key custody is not on the slide); `regcontest/signing.py`.

**21. Your slides mention OPA, DiCE and MLflow. Are they in the system?**
No. They are the production design target and the slide labels them so. The running slice uses its own counterfactual
search, a declarative policy bundle and a pinned model file.
Point to: Slide 14.

## E. Regulation

**22. Which RBI obligations must an artifact cover, and how is that "enforced in code"?**
I read RBI's grievance-redressal rules as five obligations an artifact must cover (the report calls this "RBI Section
6"); the labels 6.1 to 6.5 in my code are my own, not RBI paragraph numbers (see question 54). The assembler refuses to
emit an artifact whose mapping is incomplete: it raises, and no partial artifact is released; no automatic decision goes
out and a human decides. In the committed evaluation of the slice, 400 applications produced 361 artifacts, all 361
fully covered, and 39 were refused by this gate; so the 100% is a property the gate enforces. The demo shows such a case
as "No automatic decision"; the submitted slice's raw endpoint answers it with a server error, a known defect.
Point to: Slide 38 — RBI grievance-redressal mapping; demo step 10 (5 of 5 mapped);
`regcontest/assembler.py` `generate_artifact()` line 48; `regcontest/regulation.py` `assert_coverage()`.

**23. Does using RegContest make a bank compliant?**
No. It is a mechanism that makes specific obligations checkable per decision, under my reading of RBI's rules. It has
not been reviewed by a regulator or a bank's compliance function, and I give no legal opinion.
Point to: Slide 38 ("Mechanical satisfiability, not regulatory approval").

**24. Why do you cite the EU AI Act and the FCRA if the implementation is Indian?**
For motivation: Article 14 concerns human oversight and Article 86 the right to an explanation of an individual
decision, and the FCRA and ECOA adverse-action notices give a notice of reasons. Regulation already requires adjacent
protections: a grievance channel, an explanation, a notice of reasons; none prescribes a mechanism to contest at decision
time. Only the five RBI grievance-redressal obligations are mapped in code; the other laws are cited, not implemented.
Point to: Slide 3 — Decided in seconds, contested in days.

**25. The artifact contains the customer's financial data. What about privacy?**
The full artifact goes to the customer and stays with the bank. For a third party there are two tools. Selective
disclosure reveals one field with a Merkle proof against the signed root and nothing else. The zero-knowledge dominance
proof shows that a contest dominates a certificate without revealing the contested values; it costs roughly half a second
to a second each to prove and to verify, with a proof of about 135 to 140 KiB, against 0.83 ms for the plain re-decision;
the live figures are on screen. It exists in the reference implementation only; the report's harness does not include it
(question 50).
Point to: Slide 12 — Phase 2: trust and generality; demo step 11; Auditor tab, zero-knowledge section;
`regcontest/merkle.py`, `regcontest/zkp.py`.

## F. The demo

**26. Is this demo mocked?**
No. The page calls a local server that mounts the unmodified reference implementation, and every value on screen is
returned by it in that moment; I can type an input you choose. The model-call counts for a decision and for a contest are
measured by a counter wrapped around the model's predict function, and so are the auditor's calls. A typed applicant can
also come back as "No automatic decision" (question 58). What is not real is stated on screen: the bank is fictional, the
applicants are synthetic, and evidence is declared, not verified. The offline file is different: it is a replay of a
recorded run and carries a REPLAY badge.
Point to: the console window of `start_demo.bat`; "Examiner what-ifs" in `demo/DEMO_PLAN.md`;
`RegContest-Final-Review/demo/server/demo_server.py`.

**27. Show me the code behind what I just saw.**
The re-decision is `redecide()` in `regcontest-vertical-slice/regcontest/redecision.py`: the imports at lines 26–34
contain no model, the checks run in the order shown on screen, and the function ends in an escalation. The decision-time
side is `generate_artifact()` in `assembler.py`, with the two refusal gates at lines 40–41 and 48.
Point to: "Code walkthrough route" at the end of this document.

**28. Why is the model called 30 times at decision time? I thought it was called once.**
It is consulted only at decision time, not only once. For Priya: 1 call to score the application, 19 to verify
counterfactual candidates against the model, and 10 to score the certificate points. The screen says 11 score
certificates: the application's own point, already scored, plus 10 new ones. That is the design: pay at decision time so
that the contest needs no model. An approved application such as Arjun's takes 1 call, because an approval needs no
counterfactuals or certificates; his score shows as 1.000. Vikram, rejected by the hard FOIR clause, shows 48 calls
(1 + 38 + 9): counterfactuals and certificates are built for every rejection, policy rejections included. The "at
decision" counter in the top bar adds up every application of the session.
Point to: demo step 2 (the per-stage call badges); Slide 9 — Architecture: Phase 1 + Phase 2.

**29. What stops a customer lying about the evidence?**
Nothing in this project. Evidence is declared, not verified, and the screen says so. The re-decision is conditional: if
the claimed values are true, this is the decision. In a bank, document verification would come before the re-decision is
honoured; building that is future work.
Point to: demo step 5; Slide 20.

**30. What exactly did the officer's re-assessment do?**
It ran the full pipeline on the contested values, and that path does call the model: the score was 0.895, above the
approval cutoff of 0.50, so the decision was approved. A new signed artifact was issued for the re-assessed figures.
Linking it to the old artifact and revoking the old one is not implemented: the officer path belongs to the demonstration
layer, and the old artifact would still verify. The officer's record is bookkeeping kept in the page. That model call is
counted separately, under "at officer review" in the top bar; the contest counter stays at 0.
Point to: demo step 8; `POST /demo/api/reassess` in `demo/server/demo_server.py`.

**31. What if the server dies now?**
I restart it with one double-click; issued artifacts are held in memory, so the story begins again from step 1. If it
does not come back, I have a single-file offline replay of a recorded run, a screencast, and twelve backup slides, one
per step.
Point to: "The fallback ladder" in `demo/DEMO_PLAN.md`; Slides 25–36 — Demo backup, one step per slide.

## G. Limitations and honesty

**32. [HARD] What is the weakest part of this work?**
External validity. Three things I have not shown: that real customers' contestations fall inside the provable region as
often as my simulated ones do; that loan officers and customers actually find the artifact more useful than today's
notice, because the human study has a protocol fixed in advance (Appendix E of the Phase-2 report) but has not been run;
and that the system behaves in a bank's environment, because there is no deployment and the sustained load run was not
executed. What I have shown is narrower and, I believe, solid: the mechanism is sound under stated assumptions, it is
implemented, and on four datasets it decides a large share of simulated contests without the model and without an
observed unsound decision. The second weakness is scope: it needs a monotone-constrained or tree model.
Point to: Slide 20; Slide 19 — From the Phase-1 ESA to today.

**33. Why was the user study not run?**
It was not conducted within the project period, and there is no human data. Rather than run a small convenience study
and present it as evidence, I fixed the protocol in advance; it is Appendix E of the Phase-2 report: within-subject,
each rater sees 12 contestation cases in two conditions, a pilot of 5 to 8 raters and a planned sample of about 34, with
perceived correctness as the primary outcome. An earlier, smaller draft (8 to 12 assessors, 10 vignettes) is in the
Phase-2 folder, and Appendix E replaces it. The appendix calls itself a pre-registration: committed and printed before
any data existed, in the report, not with an external registry. Ethics clearance has not been sought.
The mechanical half of recourse quality was run: 431 artifact recourse items against 432 reason-code items.
Point to: the Phase-2 report, Appendix E; Slide 18; Slide 19.

**34. Slide 3 says "contested in days". Where does that come from?**
It is illustrative wording for a manual grievance loop, not a measurement of any bank, and I say so when I present the
slide. I have no measured grievance-handling time and I do not claim one.
Point to: Slide 3.

**35. [HARD] Between 12.7% and 28.3% of mixed-feature contests still go to a human, and more on other batteries. Is that useful to a bank?**
I think so, with a caveat. Today a contest is handled by a person, with no decision-time record to start from. With the
mechanism, on the three public datasets, 12.7 to 28.3% of mixed-feature contestations escalate and the rest are decided
automatically, with no unsound automatic decision observed; and an escalated case arrives with the reason and the proven
bounds attached, as you saw in step 7. The share depends on what customers ask. On the self-interested battery, which the
report calls the realistic case, the same artifact escalates 47.9 / 26.1 / 24.9% on German / HELOC / Taiwan; on the
random battery, 18.6 / 8.8 / 7.1%. The slice figure of 17.89% is a random battery, the easiest kind. The caveat is that
all of these are simulated contest distributions. Whether real contests look like them is not known, so I present the
figures as what the mechanism can do, not as a forecast of a bank's workload. I also would not want it to be zero: the
remaining cases are those where a human should decide.
Point to: Slide 16; Slide 20; demo steps 7 and 8; the Phase-2 report, section 6.7b.

## H. Publication, process and report format

**36. [HARD] The guidelines ask for publication proof. Where is it?**
I do not have one, and the slide says so. The manuscript is complete, in Springer format, thirteen pages, and it has not
been submitted; I claim no submission and no acceptance. Earlier in Phase 2 I named FAccT, AIES and an ICAIF workshop
track as intended venues; none is chosen. The Springer format is the template the university provides for the paper
deliverable; a chosen venue would need reformatting. What I can show today is the finished manuscript and its source.
Point to: Slide 21 — Publication status and future work;
`RegContest-Phase2-ESA-Submission/PES2PGE24DS217_VijayHegdeBK_fullpaper.pdf` (open in a viewer); source in
`RegContest-Phase2-ESA-Submission/overleaf-journal-paper-v2/`.

**You must fill this in:** whether the arXiv preprint named as a next step at the Phase-2 third review was posted. That deck (`presentations/phase2_third_review/RegContest_Phase2_Third_Review.pptx`, slide 8) lists "arXiv preprint to establish the timestamp"; no posting is recorded anywhere in the repository.

**37. What changed between Phase 1 and Phase 2, and were there panel remarks?**
Phase 1 delivered the mechanism, the theorems and the vertical slice, with an honest gap: most contests escalated.
At the Phase-1 review I committed to six items. Five are done: the enlarged region, the drift detector, multi-agent flows
scoped as provenance, cryptographic verifiability, and the second use case. The sixth, the user study, has a protocol
fixed in advance (Appendix E of the Phase-2 report) but was not run. No panel remarks were recorded from the earlier
reviews, so the slide tracks my own commitments.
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
it cannot re-decide anything. The notice shows indicative factors, which come from the slice's analytic scorer and are
not SHAP values of the ensemble (question 59); the mechanism rests on counterfactuals and certificates.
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

**44. Why a Merkle tree, and not something else: a blockchain, a signature on each field, or newer schemes?**
Because the job is narrow: prove one field of a signed decision record to a third party without handing over the rest.
The whole artifact is signed, but that signature can only be checked with every field. The Merkle tree adds one extra
signature, over a 32-byte root. The artifact's 20 content fields are the leaves, so proving the decision takes 5 sibling
hashes, checked with plain SHA-256: no trusted setup, no new library. A signature on each field would mean 20 signatures
per decision. A salted hash list, as in SD-JWT, is the closest alternative and would also work; it sends all 20 hashes
instead of 5. BBS signatures add unlinkable proofs and KZG commitments constant-size ones, but both need pairing-based
cryptography, and KZG a trusted setup; this problem needs neither. A blockchain solves consensus between parties who
distrust each other; one bank's records do not need that.
If pressed: the tree does not stop the bank from signing two different records for one decision; an append-only log, as
in Certificate Transparency, would make that detectable, and it is production design, not built (question 20). The
leaves are not salted, so a sibling hash lets a verifier confirm a guess of a low-entropy neighbouring field: the decision
and the cutoffs sit side by side, so disclosing either lets a verifier test guesses of the other. Production would salt
each leaf, as SD-JWT does, and hash leaves and inner nodes differently, as RFC 6962 does. A Merkle proof reveals the
value; to prove a property without revealing it, the project uses the zero-knowledge proof (question 45).
Point to: Slide 12 — Phase 2: trust and generality; demo step 11; `regcontest/merkle.py`; `regcontest/assembler.py`
`disclose()`.

**45. Why not ZK-SNARKs for the zero-knowledge proof?**
The statement is simple, dominance on each feature, which is a set of range proofs. Pedersen commitments with
sigma-protocol range proofs need no trusted setup and the code is short enough to audit; it is written in pure Python.
The price is size and time: a proof of about 135 to 140 KiB, and roughly half a second to a second each to prove and to
verify; the live figures are on screen. A SNARK would give smaller proofs at the cost of a circuit toolchain; I did not
build that.
Point to: Slide 12; `regcontest/zkp.py` `prove_dominance()` and `verify_dominance()`.

## J. Provenance

**46. Your Phase-2 bundle carries PROVENANCE.md and hashes.json. Do they still match the result files?**
Not for one file, and I prefer to say so myself. The bundle's hash record was written on 25 August 2026, from a working
tree that PROVENANCE.md itself marks as not clean. For `experiments/results.json`, the file behind the four-dataset
figures, it hashed a working-tree version of 259,752 bytes that was never committed as such. The committed versions are
those of 9 August 2026 (249,170 bytes) and 24 November 2026 (247,541 bytes, today's file). The cited figures are
identical in the August commit and today: 309,600 tested evaluations with no unsound automatic decision, and
mixed-feature escalation of 69.2 / 75.3 / 82.3% falling to 28.3 / 12.7 / 15.1%. The deck's `numbers.json` records the
SHA-256 of every file it read, so today's figures are pinned to today's files. The submitted bundle is unchanged.
Point to: Slides 40 onwards — Where every number comes from; `RegContest-Final-Review/deck/numbers.json`, field
`source_files`; `RegContest-Phase2-ESA-Submission/PROVENANCE.md`.

## K. Differences from the submitted Phase-2 deck and report

One explanation covers this whole section: there are two code bases. The Phase-2 report describes the four-dataset
harness. The demo, and the slide figures labelled "vertical slice", come from the reference implementation. Name the base
each time.

**47. Your report says 34 tests pass. Today you say 75. Which is it?**
Both, for two code bases at three moments. The report's 34 is the property suite of the four-dataset harness when the
report was written. The executed run in the submitted Phase-2 notebook shows 42 passed and 2 skipped. The 75 are the
tests of the reference implementation, which is what the demo runs and what I can run here.
Point to: the submitted Phase-2 notebook, Part 4 — The test suite; Slide 14 — Technologies used; Slide 39 — Reproduce
and run.

**You must fill this in:** confirm from your own history why the report says 34 and the notebook 42. Until you have, say only what each document shows. Know also that the bundle's `README.txt` gives one more figure for the notebook: 32 passed, 2 skipped.

**48. Where is 72.94% to 17.89% in your report?**
It is not in the report. The report covers the four-dataset battery. That figure belongs to the reference
implementation: `regcontest-vertical-slice/eval_results.json`, key `E4_region_enlargement`, and it is recorded in
`RegContest-Phase2/PHASE2_V2.md`. The submitted Phase-2 deck showed the same run's 654 contestations. The same holds for
453 of 453, 361 of 361 and 87.43 ms: they are figures of the reference implementation, and today's slides label them
"vertical slice".
Point to: Slide 16; `regcontest-vertical-slice/eval_results.json`; `RegContest-Phase2/PHASE2_V2.md`.

**49. Your submitted Phase-2 deck said "a 4× larger re-decidable region". Where does the 4× come from?**
It was loose wording, and I no longer use it. The 4 matches the fall in escalation: 72.94 divided by 17.89 is about 4.1.
The set of contests decided automatically grew from 177 to 537 of 654, which is about three times. So the 4 described
the fall in escalations, not the size of the region. Today I quote the counts.
Point to: Slide 16; `regcontest-vertical-slice/eval_results.json`, key `E4_escalation_completeness`.

**50. Your report says zero-knowledge is "designed, not built". Today you run a zero-knowledge proof. Which is true?**
Both are true, of different code. The report and the paper describe the four-dataset harness, whose claims do not
include zero-knowledge, and the submitted deck lists zero-knowledge predicates as future work. In August 2026 I added a
sigma-protocol proof of one predicate, certificate dominance, to the reference implementation: `regcontest/zkp.py`,
recorded in `RegContest-Phase2/PHASE2_V2.md`, with tests in `tests/test_v2.py`. That is what the Auditor tab runs. Three
things are not done: general zero-knowledge predicates, its use in the four-dataset evaluation, and a mechanised proof
of it.
Point to: Slide 12; Auditor tab, "Zero-knowledge proof (optional)"; `regcontest-vertical-slice/regcontest/zkp.py`;
`RegContest-Phase2/PHASE2_V2.md`.

**51. [HARD] Your report calls signed score certificates a model-extraction oracle. Why does the demo show scores and cutoffs?**
Yes, it does, and the report is right about it. The reference implementation that the demo runs publishes raw
point-and-score certificates and the two cutoffs, 0.40 and 0.50; you can see scores such as 0.142 and 0.525 on screen.
The report identifies exactly that as an extraction channel. Its answer, the cutoff-free band certificate with the
leakage theorems 4.3 and 4.4, is in the four-dataset harness, in the submitted notebook (`placement.py`), not in the
demo. What was measured: a surrogate trained on leaked certificates reaches 42 to 55% fidelity on the three public
datasets, against 75 to 84% for the same number of direct queries. Band and raw certificates are close on that measure,
so I do not claim that bands lower it. A binary-search adversary still localises about ten bits in ten queries, the
maximum for yes-or-no answers, so the practical defence is a budget on contestations.
Point to: Slide 6; Slide 11; the Phase-2 report, section 4.4 (the band artifact) and section 6.4 (the measurements); the
submitted Phase-2 notebook, section 1.3, `placement.py`.

**52. Report section 1.2 lists Merkle disclosure and the drift detector under Phase 1. Your slides say Phase 2. Which is it?**
The work is the same; the two documents draw the line in different places. What the record shows: the Phase-1 ESA deck
listed a drift detector and cryptographic verifiability as Phase-2 items, and the submitted Phase-2 deck reports both as
done in Phase 2, the second through Merkle disclosure. Today's slides follow that. Section 1.2 of the report groups all
reference-implementation work as the earlier line and reserves "Phase 2" for the box and band work.
Point to: Slide 19 — From the Phase-1 ESA to today; the Phase-2 report, section 1.2.

**You must fill this in:** the months in which the Merkle disclosure and the drift detector were actually built. Run `git log --format="%ad %s" --date=short -- regcontest-vertical-slice/regcontest/merkle.py` (and the same for `drift.py`) in your own clone. The copy in which this file was prepared has a shallow history: its first commit, 9 August 2026, already contains both files, so it does not show when either was written.

**53. Which other figures on the slides differ from the report, and why?**
Three, each explained by the two code bases. Re-decision p95: at most 0.73 ms in the report, which is the four-dataset
harness; 0.99 ms on the reference implementation. Decision-time overhead: 85.8 to 22.0 ms in the report, the Phase-2
code base before and after optimisation; 87.43 ms on the unoptimised reference implementation. Products: the report runs
three at portfolio scale in the harness; today I show one second use case, the credit-card limit, in the demo. I name the
base each time I quote a figure.
Point to: Slide 17; Slide 12; the Phase-2 report, Table 6.11 and Table 6.7a.

## L. Regulation, again

**54. [HARD] Is "RBI section 6" in force, and where are clauses 6.1 to 6.5 in the circular?**
No, on both counts: the 2022 Guidelines have been repealed, and the labels 6.1 to 6.5 are mine, not RBI paragraph
numbers. As I read it, paragraph 6 of the 2022 Guidelines on Digital Lending has two sub-paragraphs: a nodal grievance
redressal officer, with contact details displayed and the responsibility staying with the lender; and escalation to the
RBI's complaint system if a complaint is not resolved in 30 days. Those Guidelines were consolidated into the Digital
Lending Directions of May 2025, where grievance redressal is paragraph 11. Written reasons for a rejection come from the
Fair Practices Code. Five-year retention and "actionable reasons" are my wider reading of good practice, not text of
paragraph 6. What I claim is narrower: each of the five obligations I chose maps to an artifact field, and the code
refuses to emit without it. I do not claim regulatory compliance. The report says the artifact is bound
"clause-by-clause to RBI Section 6"; it should have said this, and I say it now.
If asked about retention: in the slice the retention obligation (label 6.4) is set as satisfied in the code; nothing
stores records for five years, and the demo keeps artifacts in memory.
Point to: Slide 38 — RBI grievance-redressal mapping; Slide 23 — References, reference [9].

**You must fill this in:** read paragraph 6 of the 2022 Guidelines and paragraph 11 of the 2025 Directions on rbi.org.in before the review and correct this answer if your reading differs; the text here was checked against copies of the circular, not on the RBI site.

**55. The artifact names an "RBI Master Direction on Lending — FOIR Cap". Which Master Direction is that?**
None that I rely on. The 0.50 cap is the fictional bank's internal credit policy, clause internal.credit.4.2.1. The RBI
label is a placeholder string in the submitted reference implementation; I do not claim RBI mandates it. As I read the
rules, RBI does not set a 50% FOIR cap for unsecured personal loans; its 50% household-repayment limit applies to
microfinance loans. The demo page shows the clause as the bank's credit policy.
Point to: demo step 3 and step 9; `regcontest-vertical-slice/regcontest/manifests.py`.

## M. Base paper and process

**56. Which is your base paper, what did you replicate, and how do you improve on it?**
Two base works are designated; I compared against them, and I did not replicate numbers, because neither publishes any.
The primary one is Moreira and colleagues, 2025, the contestability assessment scale, reference [4]. The secondary is
Szpruch and colleagues, 2026, the bank-side governance framework, reference [1]; my Phase-1 files cite it as Sudjianto
2026. One proposes requirements and an assessment scale, the other a governance framework. What I did: a qualitative
capability comparison of the status quo, the assessment scale, the governance framework and RegContest, and a computed
comparison of recourse quality against a reason-code baseline. No numerical replication and no scoring with the
assessment scale was built. The improvement is a mechanism that acts at decision time, with a soundness guarantee and
measured results on four datasets.
Point to: Slide 5; Slide 18.

**You must fill this in:** confirm this matches what you told the panel in Phase 1; the Phase-1 ESA deck (slide 7) said "Phase-1 reproduces the baselines" and, for CAS, "Reproduced as a baseline".

**57. Is the report signed and submitted, and was it checked for similarity?**
Say the true status of each of the three, and say "not yet" where that is the answer. The guideline asks for a project
report prepared to the approved guidelines and signed by the guide and the Head of the Department, and for the weekly
meetings with the guide to be documented.
Point to: the certificate page of the Phase-2 final report; your record of meetings with the guide.

**You must fill this in:** signed by the guide and the head of department (yes / no, date); submitted on (date, where); similarity check (done / not done, percentage).

## N. Data, model and demo, again

**58. What happens to an applicant for whom no counterfactual exists?**
No automatic rejection is released, and a human decides. In the committed evaluation of the slice this happened for 39 of
400 applications, which is 15% of the would-be rejections; in the card-limit run, for 82 of 2,000. The model's outcome
was a rejection, but no single-feature change was found that flips it, so the assembler's second gate refused to emit an
artifact. It happens because a customer can change only income, existing EMIs and the requested EMI; for a very low
bureau score no single such change is enough. The demo shows "No automatic decision" on the phone and puts the case in
the officer's Work queue under "Needs a human". This is the price of the 100% coverage, which is counted over the
artifacts that were emitted.
Point to: demo, "Someone else" with a weak applicant (for example Priya's figures with CIBIL 600; in the offline replay
only the "Someone else" figures of `demo/DEMO_PLAN.md` replay);
`regcontest/assembler.py` line 48; Slide 20 — Limitations.

**59. Are the factors on the notice SHAP values of the XGBoost model?**
No. They are indicative. They come from the slice's analytic monotone scorer, a fixed linear form with the same weights
as the rule behind the synthetic labels. They are not SHAP values or any attribution of the 120-tree ensemble, and
nothing in the soundness argument or in the re-decision uses them. That is also why "Existing EMIs" can show as "in
favour" for Priya: she is slightly below the reference EMI level, while reducing her EMIs is still a verified way to flip
the decision. The three changes on the notice are the part that was verified against the model.
Point to: demo step 3 ("Indicative factors"); `regcontest-vertical-slice/regcontest/model.py`, `contributions()` of
`_XGBWrapper`.

**60. How were the synthetic labels made? Is the model not just learning your own rule?**
Yes, it is, and I say so. The slice's labels come from a disclosed monotone rule: FOIR within the 0.50 cap and a linear
latent score above zero. So the slice tests the mechanism, not predictive quality, and its AUC is not evidence. That is
why the accuracy cost is reported on the public Kaggle loan-approval set and on the three public datasets (AUC 0.736 to
0.797), where the labels are not mine.
Point to: Slide 13; `regcontest-vertical-slice/scripts/train_xgb.py`, `build_label()`.

**61. Logistic regression scores 0.973, above your chosen model. Why not use it?**
Because in that comparison the logistic model was not monotone-constrained or checked for monotonicity, so 0.973 is not
the score of a model the mechanism could use as it stands; that comparison has no monotone logistic model in it. The
mechanism itself works with any monotone scorer, and the slice ships a monotone analytic fallback. I chose boosted trees
because they are the common industry model for credit scoring and because box certificates are specific to tree
ensembles. On the three public datasets the monotone model's AUC is 0.736 to 0.797.
Point to: Slide 13 — Data and model; `data/model_comparison_real.json`.

---

## Code walkthrough route (six files, two and a half minutes)

The guidelines ask for a code walkthrough. The ninety-second version in the presentation uses files 1 and 3 only. If the
panel asks for more, open the six in this order. Files 1 to 5 are under `regcontest-vertical-slice/` (read-only); file 6
is the submitted Phase-2 notebook.

| # | File and place | What to show | Say | Time |
|---|---|---|---|---|
| 1 | `regcontest/redecision.py`, lines 26–34, then `redecide()` from line 56 | No model import. The numbered checks: 68 integrity, 73 drift guard, 85 region, 97 policy, 103 bounds. The escalate returns at 126 and 139 | "This module cannot call the model. It decides in this order, and it ends in an escalation." | 0:35 |
| 2 | `regcontest/certificates.py`, `score_bounds()` at line 83 | How certificates that the contested point dominates give a lower bound, and those that dominate it give an upper bound | "This is the whole of the proof step: comparisons against points the model scored at decision time." | 0:25 |
| 3 | `regcontest/assembler.py`, `generate_artifact()` at line 33 | Gate 1 at lines 40–41, gate 2 at line 48; the calls at 43–45 that build counterfactuals, the appeal path and the certificates, with the model passed in | "Decision time is the only place the model is passed in. Two gates refuse an incomplete artifact." | 0:25 |
| 4 | `regcontest/drift.py`, `check()` at line 37 | The comparison of the artifact's policy bundle, clause thresholds and model with the current deployment | "This is why the replay was refused after the policy change." | 0:15 |
| 5 | `tests/test_soundness.py`, then the terminal you prepared before the review, already showing the end of the full run (75 passed); live, run `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests\test_assembler.py tests\test_soundness.py -k "not random"` | 9 passed in about a second | "The claim on the slide is a test you can run. The full suite of 75 takes from half a minute to several minutes and needs one extra package, so I ran it before the session." | 0:20 |
| 6 | `RegContest-Phase2-ESA-Submission/PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb`, section 1.3, the `boxbounds.py` cell | Per-tree reachable-leaf minimum and maximum summed into a score interval | "This is the box certificate behind the four-dataset figures. It is in the submitted Phase-2 notebook, not in the slice the demo runs." | 0:30 |

Two notes on this route:

- The notebook's test cell shows 42 passed and 2 skipped, and some of its file names and docstrings say "IEEE", because
  the harness is shared with a separate paper track (question 47).
- Before the review, install httpx into the slice's environment and run the full suite once; the commands are in
  `demo/DEMO_PLAN.md`. In `regcontest-vertical-slice` they are `.venv\Scripts\python.exe -m pip install httpx` and then
  `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider`. Without httpx the full run stops with a collection error
  and runs nothing. Leave that terminal open on "75 passed". The option `-p no:cacheprovider` keeps pytest from writing a
  cache folder into the reference implementation.

If asked whether the demo is real, add `RegContest-Final-Review/demo/server/demo_server.py`: it imports the slice and
adds only the endpoints the page needs.

## Numbers to have in your head

| What | Value | Evidence base |
|---|---|---|
| Escalation, Phase 1 to Phase 2 | 72.94% to 17.89% of 654 contestations (auto-decided 177 to 537); a random battery | Vertical slice |
| Slice evaluation | 400 applications, 361 artifacts, 39 refused (15% of would-be rejections) | Vertical slice |
| Mixed-feature escalation, German / HELOC / Taiwan | 69.2 / 75.3 / 82.3% (dominance certificates only) to 28.3 / 12.7 / 15.1% (band + box artifact) | Four-dataset battery |
| Self-interested escalation, German / HELOC / Taiwan | 47.9 / 26.1 / 24.9% (band + box artifact) | Four-dataset battery |
| Random battery, German / HELOC / Taiwan | Phase-1 witness mode: 96.8 / 100.0 / 97.8% escalation; band + box artifact: 18.6 / 8.8 / 7.1% | Four-dataset battery |
| Unsound automatic decisions observed | 0 in 309,600 tested evaluations, 10 seeds | Four-dataset battery |
| What the 309,600 evaluations are | About 168,500 automatic answers; 216,000 are the budget sweep | Four-dataset battery |
| Agreement with the full pipeline inside the region | 453 of 453 | Vertical slice |
| Artifact overhead at decision time, p95 | 87.43 ms (slice); 22.0 ms (four-dataset harness, synthetic applications) | Two code bases |
| Re-decision latency | 0.83 ms median, 0.99 ms p95, single process | Vertical slice |
| Load, 500 clients | 122.5 requests/s; decide p95 3.79 s; 120 errors of 7,321 | Load test, one machine, synthetic applications |
| Drift ablation, guard off | 55 unsound of 2,891 automatic replays; guard on: every stale replay escalated | Four-dataset battery |
| Recourse quality | Artifact 100% on four criteria; baseline 71.5% actionable, 0% on the other three | Vertical slice |
| Cost of monotonicity | AUC 0.993 unconstrained, 0.957 monotone, about 3.6 points | Public Kaggle set, 4,269 rows (2 of 5 features synthesised) |
| Zero-knowledge proof | Roughly half a second to a second each to prove and to verify; a proof of about 135 to 140 KiB; the live figures are on screen | Vertical slice |
| Tests | 75 pass (slice); report 34; notebook run 42 passed, 2 skipped | Two code bases |
| Demo, Priya | Score 0.142; 30 model calls at decision; 0 at contest; bound 0.525 | Live |
