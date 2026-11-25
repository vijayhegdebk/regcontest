# RegContest final review — demo plan (run of show)

This is the document to rehearse from. The words for each step are in
[`../script/FINAL_PRESENTATION_SCRIPT.md`](../script/FINAL_PRESENTATION_SCRIPT.md); how the demo is built, its API and
troubleshooting are in [`README.md`](README.md). Step ids, titles and cue lines below are those of `ui/js/rc.story.js`.

The demo follows Slide 15 — Demonstration: twelve steps, three acts. It takes 6:30, then the code walkthrough takes 1:30,
then you return to Slide 16 — Results: soundness and region.

## The story in five lines

1. Priya Nair applies to Meridian Retail Bank (fictional) for a personal loan and is rejected by the model's score.
2. With the rejection she receives a signed artifact: the clause checked, the factors, and three exact changes that flip it.
3. She closes her bike loan and contests; the runtime re-decides from the artifact alone and approves, with no model call.
4. A second claim that the artifact cannot prove is escalated to a loan officer, who runs the full pipeline with the model.
5. The bank changes policy and the old artifact is refused as stale; an auditor verifies, tampers and discloses one field.

## The cast

| Who | Where on screen | Role in the story |
|---|---|---|
| Priya Nair, salaried designer in Pune (synthetic applicant) | Left pane, "Customer": her phone, the Meridian app | Applies, reads the decision, contests twice |
| The bank's own stack | Middle pane, "Under the hood": the navy stages | Intake, FOIR policy check, credit model, decision rule |
| RegContest | Middle pane: the green stages, then the five checks and the number line | Builds the artifact at decision time; re-decides the contest without the model |
| The loan officer | Right pane, "The bank": Work queue and Case file | Sees the same signed record; decides the escalated case with the model |
| The policy desk and the auditor | Right pane: Policy desk and Auditor tabs | Change the FOIR cap; verify, tamper, disclose |

Priya's application: monthly income 62,000; existing EMIs 14,000; requested EMI 12,000; CIBIL 706; 28 months in her job.
FOIR is (14,000 + 12,000) / 62,000 = 0.419, under the 0.50 cap. The model scores 0.142, below the review cutoff of 0.40,
so she is rejected by score, not by policy.

## What the audience must remember

1. **The artifact is emitted with the decision.** Thirty model calls happen at decision time (1 score, 19 counterfactual
   probes, 10 certificate points), in the same request.
2. **Model calls at contest stay at 0.** The contest is re-decided from the signed record in about a millisecond.
3. **Where it cannot prove, it does not guess.** It escalates to a human, and it refuses a stale artifact.

## Pre-flight

### The day before

- [ ] In `RegContest-Final-Review\demo`, run `start_demo.bat --check`. Expect one `[PASS]` line per check (eight lines)
      and `ALL CHECKS PASSED - the demo is ready.` The first line must say `Model: xgboost-monotone`. If it says a
      package is missing, install it now (see `README.md`, Troubleshooting).
- [ ] Run `start_demo.bat`, press F11, and go through all twelve steps with the Right-arrow key against a timer.
      Target 6:30; the rail shows the elapsed time against 6:30.
- [ ] Double-click `offline\RegContest_Final_Demo_Offline.html` and press Right-arrow twelve times. It must show the
      amber REPLAY badge and finish on the scoreboard.
- [ ] Play `backup\RegContest_Final_Demo_Screencast.mp4` once to confirm the video player works (no sound; about 110 s).
- [ ] Open the deck and find Slides 25–30 (demo backup pictures).
- [ ] Open the two code files in the editor (see "Code walkthrough") and set the editor font large enough to read on a
      shared screen.
- [ ] Test screen sharing in the meeting tool with a second device: share the whole screen, not a single window, because
      you will move between PowerPoint, the browser and the editor.

### 30 minutes before

- [ ] Restart the laptop or close everything except PowerPoint, the browser, the editor and the meeting tool. Plug in power.
- [ ] Notifications off (Windows: Focus assist / Do not disturb). Phone on silent. Close mail and chat.
- [ ] `start_demo.bat --check` once more. Then `start_demo.bat`; leave its console window open and minimised.
- [ ] Browser: one window, one tab, `http://127.0.0.1:8000/` (or the address the console printed). Zoom 100% (Ctrl+0).
      Full screen (F11). The top bar must show the green LIVE chip and "FOIR cap 0.50".
- [ ] Run the story once to warm up, then press R and confirm "Restart story". The rail must be back on step 1 with
      "Model calls 0 at decision".
- [ ] Have the offline file open in a second browser window, minimised, already showing step 1.
- [ ] Editor: `redecision.py` at line 26, `assembler.py` at line 33, in two tabs.

### 2 minutes before

- [ ] Browser on step 1 ("Meet Priya" highlighted, cue visible), full screen.
- [ ] PowerPoint in presenter view on Slide 1.
- [ ] Share the entire screen. Ask the panel to confirm they can read the slide.
- [ ] Timer at zero. Water within reach.

## The twelve steps

One press of Right-arrow (or Space, or the Next button) performs each step exactly as a user would, with the real
controls. Do not click inside the panes while a step is playing; wait for the Next button to stop showing "Running".

| Step | Clock | Who acts | Press | Say (the cue line) | What the panel sees | The claim it proves | Links to |
|---|---|---|---|---|---|---|---|
| Step 1 — meet | 0:20 | Customer | Right-arrow | This is the loan app of Meridian Retail Bank, a fictional bank. Priya, a designer in Pune, is applying for a personal loan to consolidate her bike loan. | The phone with her form filled in; obligations 41.9% of income, under the 50% limit | The setting is honest: a fictional bank, a synthetic applicant | Slide 3 |
| Step 2 — apply | 1:10 | Customer, then the bank stack, then RegContest | Right-arrow | Watch the middle panel. First the bank's own stack runs: intake, the FOIR policy check, the credit model, the decision rule. Then, in the same request, RegContest builds the contestability artifact. The model is consulted now, at decision time; her contest will not need it. | Navy stages, then green stages; the top bar reaches "30 at decision"; REJECTED | The artifact is co-emitted with the decision, and the model is consulted at decision time | Slide 9 |
| Step 3 — notice | 1:50 | Customer | Right-arrow, then click "Compare: the notice you would get today" and close it | She is rejected. But look at what she receives: the clause that was checked, the factors behind the score, and three precise changes, each already verified to flip the decision. | The decision screen: clause, factors, "What would change this decision" with existing EMI to 9,800, income to 74,400, requested EMI to 8,400 | Recourse is quantified and verified, unlike a reason-code notice | Slide 7, Slide 18 |
| Step 4 — bankview | 2:10 | Bank officer | Right-arrow | On the bank's side nothing is waiting for a human. The officer's case file shows the same signed record the customer holds. | "Needs a human 0"; the case file with clause, derivation tree and artifact | One record, three readers | Slide 7 |
| Step 5 — contest | 2:35 | Customer | Right-arrow | Priya closes her bike loan. Her existing EMI falls from 14,000 to 9,800, exactly the first option the artifact offered, and she attaches the closure letter. | The contest form with the one change and the attached letter | The appeal path was computed in advance; evidence is declared, not verified | Slide 7 |
| Step 6 — redecide | 3:15 | RegContest runtime | Right-arrow | Approved, in about a millisecond, and the model was not called. Her new position is at least as good as a point the model already scored 0.525 at decision time. Because the model is monotone, that is a proof, not a prediction. | Five checks pass; the number line with the bound at 0.525 right of the 0.50 cutoff; APPROVED; "0 at contest" | Sound model-free re-decision (Theorem 1) | Slide 10 |
| Step 7 — escalate | 3:50 | Customer, runtime, then the bank | Right-arrow | Now a different claim: her credit score has improved to 760. No certificate lies along that axis, so nothing can be proven. The runtime does not guess. It hands the case to a human, with the reason attached. | The proven range starts at 0.142 with no upper bound and crosses both cutoffs; ESCALATED; the case appears in the work queue | Correctly or not at all (Theorem 2) | Slide 10, Slide 20 |
| Step 8 — officer | 4:30 | Bank officer | Right-arrow | The loan officer runs the full pipeline on the new figures. This path does call the model; it approves, and a fresh signed artifact replaces the old one. A human decides exactly where the mathematics stops. | The officer's case file; the model scores 0.895; APPROVED; the decision is recorded; the phone shows the result | Escalation goes to the full pipeline and a human; the model call is counted separately | Slide 9 |
| Step 9 — drift | 5:10 | Policy desk, then the runtime | Right-arrow | Promises age. If the bank tightens the FOIR cap from 0.50 to 0.40, every artifact issued under the old cap is stale. The contest that was approved a minute ago is now refused and sent to a human. | The policy desk with the cap at 0.40; the chip in the top bar turns amber and stays amber; the drift check stops the replay and names the two drift findings | Stale artifacts are never replayed | Slide 12 |
| Step 10 — audit | 5:35 | Auditor | Right-arrow | An auditor needs neither the model nor the bank's word. Signature, derivation completeness, RBI section 6 coverage and the Merkle root all verify from the artifact alone. | Four checks pass; the RBI section 6 table shows 5 of 5 | Third-party verification without the model; regulation bound in code | Slide 9, Slide 32 |
| Step 11 — tamper | 6:10 | Auditor | Right-arrow | Change one field and verification fails. And the bank can disclose a single field, only the decision, with a proof, revealing nothing else. | "rejected" changed to "approved": signature and Merkle root fail; the disclosed field verifies; the forged value fails | Tamper evidence and selective disclosure | Slide 12 |
| Step 12 — close | 6:30 | Everyone | Right-arrow | Everything on the left came from the system running in front of you. The middle column is the committed evaluation run. The right column is what this project has not done. | The scoreboard: "Live, this session"; "Measured in the committed evaluation run"; "Not done, and not claimed" | Live values, committed values and gaps are kept apart | Slide 16, Slide 20 |

### What to point at, act by act

**Act 1, the decision (steps 1–4).** In step 1 circle the FOIR meter on the phone with the mouse. In step 2 keep the mouse
still until the stages finish, then point at two things only: the boundary between the navy and the green stages, and the
"30 at decision" counter in the top bar. Do not read the stage names aloud. In step 3 move the mouse down the three changes
one by one. In step 4 point at "Needs a human 0" first, then at the artifact in the case file.

**Act 2, the contest (steps 5–8).** In step 5 point at the single changed number and at the attached letter. In step 6 wait
for the verdict, then point in this order: the five ticks, the bound on the number line, the big "0 model calls", and the
measured time. This is the centre of the whole review; pause for two seconds before speaking. In step 7 point at the bar
that crosses both cutoffs, then at the new item in the work queue. In step 8 point at the score the officer obtained and at
the counter in the top bar: the contest figure is still 0.

**Act 3, trust (steps 9–12).** In step 9 point at three things, which all stay on screen for as long as you talk: the
amber chip in the top bar ("FOIR cap 0.40 - changed for this demo"), the stale artifacts listed on the policy desk, and
the refusal in the middle pane. The cap goes back to 0.50 by itself: the first thing step 10 does is press "Restore 0.50"
for you, and the chip turns back. In step 10 point at the four ticks, then the 5 of 5. In step 11 point at the two failed checks, then at the disclosed
field. In step 12 run the mouse down the left column, then stop on the right column and say nothing for a moment.

Known behaviour to be ready for:
- The third counter in the top bar, "at officer review", counts the model calls made by the officer's full
  re-assessment. In step 8 it shows 1. After a re-assessment that ends in a rejection it is larger, because the pipeline
  then also builds counterfactuals and certificates.
- If you stop on step 9 and take a question, the bank stays on the tightened 0.40 cap. Any step you run next restores
  0.50 first, so the rest of the story is not affected; applications you submit by hand while the chip is amber are
  decided under the 0.40 cap.
- Timings are measured live and differ slightly on every run. Say "about a millisecond", never a fixed figure.
- Decision ids are random on every run.
- Reloading the page (F5) keeps the story where it was. If the console window was closed and the server restarted, the
  page says so and starts again from step 1.

## Code walkthrough (90 seconds)

Have these open before the review, in this order, in one editor window with two tabs. Do not scroll through them live
beyond what is listed; three places in the first file, two in the second.

**File 1: `regcontest-vertical-slice/regcontest/redecision.py`** (152 lines)

| Show | Lines | Say |
|---|---|---|
| The imports at the top | 26–34 | "These are all the imports of the re-decision runtime: drift, certificates, manifests, policy, signing. There is no model import, so this module cannot call the model." |
| The order of checks in `redecide()` | 56, then the numbered comments at 68 (integrity), 73 (drift guard), 85 (region test), 97 (policy side), 103 (model side: bounds) | "The order is the order you saw on screen: signature, drift guard, region, hard policy clauses re-evaluated analytically, then the certificate bounds. Lower bound at or above the approve cutoff, line 108: approve. Upper bound below the review cutoff, line 114: reject." |
| The final escalate return | 126–129 (certificates) and 139–141 (end of the function) | "When the bounds do not pin a band, it returns an escalation. The last statement of the function is an escalation as well. There is no default approve and no default reject." |

**File 2: `regcontest-vertical-slice/regcontest/assembler.py`**, function `generate_artifact()` (line 33)

| Show | Lines | Say |
|---|---|---|
| Gate 1: derivation completeness | 39–41 | "If the derivation tree does not account for every input, the assembler raises AssemblyRefused." |
| Gate 2: RBI section 6 coverage | 47–48 | "If the RBI section 6 mapping is incomplete, assert_coverage raises. No partial or non-compliant artifact is ever released." |

If the panel wants more code, the longer route (five files) is in `../script/FINAL_QA_PREP.md`, "Code walkthrough route".
These files belong to the submitted reference implementation: open them read-only and do not edit them.

## Examiner what-ifs you can take safely

All of these were run against the live system and have known outcomes. They change nothing in the story's claims: every
one of them is answered with 0 model calls at contest.

How to enter one by hand: the safest moment is after step 12, during questions. Press R and confirm, press Right-arrow
three times (Priya's decision is back in about fifteen seconds), then on the phone click "Something else has changed",
type the new value into one field only, and click "Submit contest". The fields are Monthly income, Existing EMIs,
Requested EMI, CIBIL score and Time in current job. It also works in the middle of the story, from Priya's decision
screen, after step 3.

| The examiner asks | Type | Outcome | Why |
|---|---|---|---|
| "What if her income rises instead?" | Monthly income 74,400 | APPROVED from the artifact | Certificate lower bound 0.564, at or above 0.50 |
| "What if it rises a little less?" | Monthly income 70,000 | REJECTED from the artifact: "provably not enough" | Upper bound 0.340, below the review cutoff 0.40 |
| "What if she asks for a smaller loan?" | Requested EMI 8,400 | APPROVED from the artifact | It is one of the three counterfactuals |
| "What if she asks for a bigger loan?" | Requested EMI 18,000 | REJECTED by the hard clause, analytically | FOIR becomes 0.516, above the 0.50 cap |
| "What if she pays off only part of the bike loan?" | Existing EMIs 11,900 | ESCALATED | Bounds 0.142 to 0.455 straddle the review cutoff. The officer's full re-assessment then gives REJECTED (score 0.345) |
| "And a bit more than that?" | Existing EMIs 10,500 | ESCALATED | The officer's full re-assessment gives MANUAL REVIEW (score 0.408) |
| "What about something that is not a model feature?" | Tick "Something that is not on the form" (the purpose of the loan) | ESCALATED | The feature is outside the re-decidable region |
| "Show another applicant." | On the phone's home screen choose Arjun Mehta | APPROVED at decision time, 1 model call | An approval needs no counterfactuals or certificates |
| "Show one that needs a human at decision time." | Farah Qureshi | MANUAL REVIEW, score 0.480, lands in the work queue | The score is between the two cutoffs |
| "Show one rejected by policy." | Vikram Rao | REJECTED by the hard FOIR clause | FOIR 0.611, above the 0.50 cap |
| "Is the zero-knowledge proof real?" | Right pane, Auditor tab, "Build and verify the zero-knowledge proof" | Built and verified on the server in about a second | Proves dominance without revealing the contested values |
| "Does it work for another product?" | Menu (top right), "Another product: credit-card limit" | A card-limit decision through the same pipeline | A second manifest, same code |

For the two escalated what-ifs, open the case in the Work queue and run the officer's full re-assessment in the case
file, exactly as step 8 does. Do not improvise other values in front of the panel unless you say first: "I have not
tried this one; the system will either prove it or escalate."

## The fallback ladder

All four rungs exist in this folder (checked on 25 November 2026). Go down one rung at a time and do not go back up
during the review.

| Rung | What | Use it when (exact trigger) | Say while switching |
|---|---|---|---|
| 1. Live | `start_demo.bat`, browser at `http://127.0.0.1:8000/` | The default | |
| 1a. Retry | Press Right-arrow again, or do the step by hand | A toast says "This step did not complete" or "could not be run automatically" | "I will repeat that step." |
| 1b. Restart | Press R and confirm, then Right-arrow from step 1 | The story is in a state you do not recognise | "I am restarting the story from the first step; it takes a few seconds." |
| 2. Offline replay | `offline\RegContest_Final_Demo_Offline.html` (the minimised second window) | The page shows "The demo is not running yet", the console window shows an error, or a retry fails twice | "The live server has stopped, so I am switching to a recording of the same run. Every value you will see is what the server returned when it was recorded; nothing is computed now, and the badge says REPLAY." |
| 3. Screencast | `backup\RegContest_Final_Demo_Screencast.mp4` (about 110 s, no sound) | The browser itself fails or screen sharing shows a blank browser | "I will play a recording of the live demo and narrate it." Then say the twelve cue lines over it; pause the video at steps 6 and 12. |
| 4. Backup slides | Deck Slides 25–30, two steps per slide; the same pictures are in `backup\screenshots\` | No video playback, or less than three minutes left | "I will show the same twelve steps as pictures taken from the running system." |

Rules for the offline replay: it contains the twelve steps, the three other applicants, the zero-knowledge proof and the
card-limit use case, as recorded. Anything else answers "That action is not part of the recorded run." Do not take
hand-typed what-ifs in replay; say "that needs the live system" and answer from the table above.

If the server dies during questions: "The server process has stopped. I can restart it in a few seconds, or answer from
the recording." Then double-click `start_demo.bat` again; the page detects the restart and begins at step 1.

## What the demo does not show, and must not be claimed from it

- **The bank is fictional and the applicants are synthetic.** Nothing here is evidence about a real bank or real customers.
- **Evidence is declared, not verified.** The closure letter is a label on the contest. Document verification is outside the project.
- **Timings are live, single-process, on this laptop.** They are not throughput or production latency. The load-test
  figures on Slide 17 come from a separate run, and the sustained thirty-minute run was not executed.
- **Only monotone features of this product are re-decidable in the demo.** The slice uses score certificates. Box
  certificates, which lift the monotonicity requirement on the changed feature, belong to the Phase-2 four-dataset
  evaluation and are not in this demo.
- **The scoreboard's middle column is the committed evaluation of the synthetic vertical slice**, not of this session
  and not of the public datasets.
- **No deployment, no bank integration, no user study.** The scoreboard's right column says so on screen.
- **The officer's decision in step 8 is a button press by the presenter**, not a study of how officers behave.

## Three-minute express path

Steps 1, 2, 3, 6, 10 and 12 (tested: the story accepts skipping, and step 6 performs step 5 itself).

| Do | Say |
|---|---|
| Right-arrow three times (steps 1, 2, 3); do not open Compare | The cue lines of steps 2 and 3 only |
| Click "Re-decided, no model" (step 6) in the story rail, then Right-arrow | "She closes her bike loan and contests." Then the cue line of step 6 |
| Click "The auditor verifies" (step 10) in the rail, then Right-arrow | The cue line of step 10 |
| Click "What you just saw" (step 12) in the rail, then Right-arrow | The cue line of step 12, then "Model calls at decision, 30. At contest, 0." |

Skipped, and how to say it in one sentence: "I have skipped three things you can ask me to show: an unprovable contest
escalating to an officer, a policy change that makes the artifact stale, and tampering with the record."

For the five-minute whole-presentation version use steps 2, 6 and 12 only: Right-arrow twice, click step 6 in the rail and
press Right-arrow, click step 12 and press Right-arrow.
