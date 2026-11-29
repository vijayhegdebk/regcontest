# RegContest final review — demo plan (run of show)

This is the document to rehearse from. The words for each step are in
[`../script/FINAL_PRESENTATION_SCRIPT.md`](../script/FINAL_PRESENTATION_SCRIPT.md); how the demo is built, its API and
troubleshooting are in [`README.md`](README.md). Step ids, titles and cue lines below are those of `ui/js/rc.story.js`.

The demo follows Slide 15 — Demonstration: twelve steps, three acts. It takes 6:30, then the code walkthrough takes 1:30,
then you return to Slide 16 — Results: soundness and region.

## The story in five lines

1. Priya Nair applies to Meridian Retail Bank (fictional) for a personal loan and is rejected by the model's score.
2. With the rejection she receives a signed artifact: the clause checked, indicative factors, and three exact changes, each verified to flip the decision.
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
so she is rejected by score, not by policy. The 0.50 cap is the fictional bank's own credit policy (clause
`internal.credit.4.2.1`), not an RBI limit; the page shows it as "Bank credit policy".

## What the audience must remember

1. **The artifact is emitted with the decision.** Thirty model calls happen at decision time (1 score, 19 counterfactual
   probes, 10 certificate points), in the same request.
2. **Model calls at contest stay at 0.** The contest is re-decided from the signed record in about a millisecond.
3. **Where it cannot prove, it does not guess.** It escalates to a human, and it refuses a stale artifact.

## Pre-flight

All commands are for the Windows laptop. To get a command window in a folder: open the folder in File Explorer, type
`cmd` in the address bar and press Enter.

### The day before

- [ ] The folder `RegContest-Final-Review` must be the one inside your git checkout, directly beside
      `regcontest-vertical-slice`. Take it from git; do not unpack a zip into another place (see the package
      `README.md`, "Getting it onto the laptop").
- [ ] In `RegContest-Final-Review\demo` run `.\start_demo.bat --check` (the form with `.\` works in cmd and in
      PowerShell). Expect ten `[PASS]` lines and, at the end, `ALL CHECKS PASSED - the demo is ready.`
      The line that begins `Reference implementation:` shows which copy of `regcontest-vertical-slice` is used.
      The line that begins `Model:` must read exactly `Model: xgboost-monotone   Signatures: ed25519`. If it shows
      another model name or `hmac`, or one of the first two checks says `[FAIL]`, the launcher prints
      `To fix the environment, run exactly this, then run the check again:` and under it one line ending in
      `-m pip install xgboost` or `-m pip install cryptography`. Run that line as printed, then run the check again.
      A failed check ends with `N CHECK(S) FAILED - fix the lines marked FAIL; if you cannot, present from the offline
      replay file.` If it stops with `Cannot find the reference implementation`, the folder is in the wrong place: see
      `README.md` in this folder, "Troubleshooting".
- [ ] Note which Python the check used: it is the path in brackets on the last line that begins `Python`. If that path
      ends in `regcontest-vertical-slice\.venv\Scripts\python.exe`, use the next commands as written. If it is any other
      Python, there is no `.venv`: type `python` in place of `.venv\Scripts\python.exe`.
- [ ] Install the test client and run the full test suite of the reference implementation once, and time it. In
      `regcontest-vertical-slice`:
      `.venv\Scripts\python.exe -m pip install httpx` and then `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider`.
      The last line must begin `75 passed`. (The option `-p no:cacheprovider` keeps pytest from writing a cache folder
      into the reference implementation.) Without httpx the run stops with `ERROR collecting tests/test_v2.py` and
      runs nothing. Write down how long the run took on this laptop.
- [ ] In the same folder try the fast command of the code route:
      `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests\test_assembler.py tests\test_soundness.py -k "not random"`.
      Its last line must begin `9 passed, 1 deselected`; it takes a second or two.
- [ ] Run `.\start_demo.bat`, press F11, and go through all twelve steps with the Right-arrow key against a timer.
      Target 6:30; the rail shows the elapsed time against 6:30.
- [ ] In F11 at 100% zoom (Ctrl+0) look at step 2: the cue in the story rail must show its last line, the one with the
      eye icon ("Middle: navy stages are the bank's ..."), without scrolling. If it is cut, press Ctrl+minus once and
      use that zoom in the rehearsal and on the day.
- [ ] At step 3 rehearse the Compare click: one click on the bar "Compare: the notice you would get today" at the
      bottom of the phone shows the reason-code notice, a second click hides it.
- [ ] After step 12 rehearse two what-ifs from "Examiner what-ifs" below: the weak applicant and the zero-knowledge
      proof.
- [ ] Double-click `offline\RegContest_Final_Demo_Offline.html` and press Right-arrow twelve times. It must show the
      amber REPLAY badge and finish on the scoreboard, whose left column is titled "Recorded run".
- [ ] Rehearse the switch to the offline replay once from step 6 and once from step 9 (see "Catching up in the replay").
- [ ] Play `backup\RegContest_Final_Demo_Screencast.mp4` once to confirm the video player works (no sound).
- [ ] Open `backup\screenshots\step-06-redecide.png` full screen once.
- [ ] Open the deck and find Slides 25–36, the demo backup, one step per slide.
- [ ] Open the two code files in the editor (see "Code walkthrough") and set the editor font large enough to read on a
      shared screen.
- [ ] Test screen sharing in the meeting tool with a second device: share the whole screen, not a single window, because
      you will move between PowerPoint, the browser and the editor. On the second device check that the panel sees the
      slide only, with no notes.
- [ ] Close the console window in the middle of a story, start `start_demo.bat` again straight away, and note which
      address the console prints (it may be `http://127.0.0.1:8001/` instead of 8000).

### 30 minutes before

- [ ] Restart the laptop or close everything except PowerPoint, the browser, the editor and the meeting tool. Plug in power.
- [ ] Notifications off (Windows: Focus assist / Do not disturb). Phone on silent. Close mail and chat.
- [ ] `.\start_demo.bat --check` once more. Then double-click `start_demo.bat`; leave its console window open and
      minimised.
- [ ] Browser: use the tab that `start_demo.bat` opened. Never open the live address in a second tab or in another
      browser: each newly opened tab restarts the story for both. Full screen (F11), zoom as found the day before.
      The top bar must show the green LIVE chip and "FOIR cap 0.50".
- [ ] Run the story once to warm up, then press R and confirm with Enter ("Restart story"). The rail must be back on
      step 1 and the top bar must read "Model calls 0 at decision".
- [ ] Have the offline file open in a second browser window, minimised, already showing step 1. (The offline file
      never talks to the server, so this second window is safe.)
- [ ] Editor: `redecision.py` at line 26, `assembler.py` at line 33, in two tabs.
- [ ] Phase-2 report PDF open in a PDF viewer at the contents page. There are two editions in
      `RegContest-Phase2-ESA-Submission\`: `PES2PGE24DS217_Phase2_Final_Report_PES.pdf` and
      `PES2PGE24DS217_Phase2_Final_Report_PES_v2.pdf`. Open the one you submitted.
- [ ] Manuscript PDF open: `RegContest-Phase2-ESA-Submission\PES2PGE24DS217_VijayHegdeBK_fullpaper.pdf`.
- [ ] Phase-2 notebook open in VS Code or Jupyter at section "1.3 Phase-2: box certificates and placement"
      (the `boxbounds.py` cell): `RegContest-Phase2-ESA-Submission\PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb`.
- [ ] A command window in `regcontest-vertical-slice` showing the end of the full test run (`75 passed`). Run
      `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider` there now (with `python` instead if there is no
      `.venv`, as found the day before) and leave the window open on `75 passed`.

### 2 minutes before

- [ ] Browser on step 1 ("Meet Priya" highlighted, cue visible), full screen.
- [ ] PowerPoint slide show on Slide 1. One screen: plain slide show (F5), no presenter view; the script on paper or on a second device. Two screens: presenter view on the laptop, the slide show on the other screen, and share that other screen.
- [ ] Share the entire screen. Ask the panel to confirm they see the slide only, without your notes.
- [ ] Timer at zero. Water within reach.

## The twelve steps

One press of Right-arrow (or Space, or the Next button) performs each step exactly as a user would, with the real
controls. Do not click inside the panes while a step is playing; wait for the Next button to stop showing "Running".

| Step | Clock | Who acts | Press | Say (the cue line) | What the panel sees | The claim it proves | Links to |
|---|---|---|---|---|---|---|---|
| Step 1 — meet | 0:20 | Customer | Right-arrow | This is the loan app of Meridian Retail Bank, a fictional bank. Priya, a designer in Pune, is applying for a personal loan to consolidate her bike loan. | The phone with her form filled in; obligations 41.9% of income, under the 50% limit | The setting is honest: a fictional bank, a synthetic applicant | Slide 3 |
| Step 2 — apply | 1:10 | Customer, then the bank stack, then RegContest | Right-arrow | Watch the middle panel. First the bank's own stack runs: intake, the FOIR policy check, the credit model, the decision rule. Then, in the same request, RegContest builds the contestability artifact. The model is consulted now, at decision time; her contest will not need it. | Navy stages, then green stages; the top bar reaches "30 at decision"; the phone shows "Not approved" with the clause and the indicative factors | The artifact is co-emitted with the decision, and the model is consulted at decision time | Slide 9 |
| Step 3 — notice | 1:50 | Customer | Right-arrow; then click the bar "Compare: the notice you would get today" at the bottom of the phone, and click it again to close | She is rejected. But look at what she receives: the clause that was checked, indicative factors, and three precise changes, each already verified to flip the decision. | The decision screen, scrolled to "What would change this decision": existing EMI to 9,800, income to 74,400, requested EMI to 8,400. The clause and the indicative factors are above them (on screen at the end of step 2). After the click: the reason-code notice | Recourse is quantified and verified, unlike a reason-code notice | Slide 7, Slide 18 |
| Step 4 — bankview | 2:10 | Bank officer | Right-arrow | On the bank's side nothing is waiting for a human. The officer's case file shows the same signed record the customer holds. | "Work queue 0" on the tab; the case file with the clause and the derivation tree | One record, three readers | Slide 7 |
| Step 5 — contest | 2:35 | Customer | Right-arrow | Priya closes her bike loan. Her existing EMI falls from 14,000 to 9,800, exactly the first option the artifact offered, and she attaches the closure letter. | The contest form with the one change and the attached letter | The appeal path was computed in advance; evidence is declared, not verified | Slide 7 |
| Step 6 — redecide | 3:15 | RegContest runtime | Right-arrow | Approved, in about a millisecond, and the model was not called. Her new position is at least as good as a point the model already scored 0.525 at decision time. Because the model is monotone, that is a proof, not a prediction. | Five checks pass; the number line with the bound at 0.525 right of the 0.50 cutoff; APPROVED; "0 at contest" | Sound model-free re-decision (Theorem 1) | Slide 10 |
| Step 7 — escalate | 3:50 | Customer, runtime, then the bank | Right-arrow | Now a different claim: her credit score has improved to 760. No certificate lies along that axis, so nothing can be proven. The runtime does not guess. It hands the case to a human, with the reason attached. | The proven range starts at 0.142 with no upper bound and crosses both cutoffs; ESCALATED; the case appears in the work queue | Correctly or not at all (Theorem 2) | Slide 10, Slide 20 |
| Step 8 — officer | 4:30 | Bank officer | Right-arrow | The loan officer runs the full pipeline on the new figures. This path does call the model; it approves, and a fresh signed artifact is issued for the new figures. A human decides exactly where the mathematics stops. | The officer's case file; the model scores 0.895; APPROVED; a fresh signed artifact is issued; the decision is recorded; the phone shows the result | Escalation goes to the full pipeline and a human; the model call is counted separately | Slide 9 |
| Step 9 — drift | 5:10 | Policy desk, then the runtime | Right-arrow | Promises age. If the bank tightens the FOIR cap from 0.50 to 0.40, every artifact issued under the old cap is stale. The contest that was approved a minute ago is now refused and sent to a human. | The policy desk with the cap at 0.40; the chip in the top bar turns amber and stays amber; the drift check stops the replay and names the two drift findings | Stale artifacts are never replayed | Slide 12 |
| Step 10 — audit | 5:35 | Auditor | Right-arrow | An auditor needs neither the model nor the bank's word. Signature, derivation completeness, obligation coverage and the Merkle root all verify from the artifact alone. | Four checks pass; the obligations table shows 5 of 5 mapped | Third-party verification without the model; obligations mapped in code | Slide 9, Slide 38 |
| Step 11 — tamper | 6:10 | Auditor | Right-arrow | Change one field and verification fails. And the bank can disclose a single field, only the decision, with a proof, revealing nothing else. | "rejected" changed to "approved": signature and Merkle root fail; the disclosed field verifies; the forged value fails | Tamper evidence and selective disclosure | Slide 12 |
| Step 12 — close | 6:30 | Everyone | Right-arrow | Everything on the left came from the system running in front of you. The middle column is the committed evaluation run. The right column is what this project has not done. | The scoreboard: "Live, this session"; "Measured in the committed evaluation run"; "Not done, and not claimed" | Live values, committed values and gaps are kept apart | Slide 16, Slide 20 |

### What to point at, act by act

**Act 1, the decision (steps 1–4).** In step 1 circle the FOIR meter on the phone with the mouse. In step 2 keep the mouse
still until the stages finish, then point at two things only: the boundary between the navy and the green stages, and the
"30 at decision" counter in the top bar. Do not read the stage names aloud. The clause and the factors are on the phone
at the end of step 2: point at them there, before pressing. In step 3 move the mouse down the three changes one by one
(each card shows "valid 60 days" beside its "Contest with this" button), then click the Compare bar at the bottom of the
phone, and click it again to close. In step 4 point at the tab "Work queue 0" while it shows (about two seconds, then the
case file opens), then at the bound clause and the derivation tree in the case file; scroll the right pane only if asked
for the artifact.

**Act 2, the contest (steps 5–8).** In step 5 point at the single changed number and at the attached letter. In step 6 wait
for the verdict, then point in this order: the five ticks, the bound on the number line, the big "0 model calls", and the
measured time. This is the centre of the whole review; pause for two seconds before speaking. In step 7 point at the bar
that crosses both cutoffs, then at the new item in the work queue. In step 8 point at the score the officer obtained and at
the counter in the top bar: the contest figure is still 0.

**Act 3, trust (steps 9–12).** In step 9 point at three things, which all stay on screen for as long as you talk: the
amber chip in the top bar ("FOIR cap 0.40 - changed for this demo"), the stale artifacts listed on the policy desk, and
the refusal in the middle pane. Say once, here or at step 3: "The 0.50 cap is the fictional bank's own credit policy, not
an RBI limit." The cap goes back to 0.50 by itself: the first thing step 10 does is press "Restore 0.50"
for you, and the chip turns back. In step 10 point at the four ticks of the checks, then at the line under them,
"Model invoked: no (0 model calls counted)", then at the caption above the table, "Obligations: 5 of 5 mapped to an
artifact field". The table shows four ticks and the word "declared" for label 6.4 (retention): the slice declares it,
and this demo keeps artifacts in memory. Say "mapped", not "discharged" or "compliant". In step 11 say "watch the right
pane" before pressing: the red rows "Signature fails" and "Merkle root fails" stay for about four seconds. When the step has finished point at the chip "altered copy rejected", then at the
disclosed field and its two result rows. If asked, click the "Tamper lab" header to bring the failed checks back.
In step 12 run the mouse down the left column, then stop on the right column and say nothing for a moment.

Known behaviour to be ready for:
- The third counter in the top bar, "at officer review", counts the model calls made by the officer's full
  re-assessment. In step 8 it shows 1. After a re-assessment that ends in a rejection it is larger, because the pipeline
  then also builds counterfactuals and certificates.
- If you stop on step 9 and take a question, the bank stays on the tightened 0.40 cap. Any step you run next restores
  0.50 first, so the rest of the story is not affected; applications you submit by hand while the chip is amber are
  decided under the 0.40 cap.
- Timings are measured live and differ slightly on every run. Say "about a millisecond", never a fixed figure.
- Decision ids are random on every run.
- Reloading the page (F5) keeps the story where it was. If the console window was closed and the server restarted,
  press F5: the page says so and starts again from step 1. Without F5, the next step that needs the server answers
  "The demo server no longer has this story: it was restarted, or the address was opened in a second tab. Press R,
  then Enter, to start again from step 1." Do that.
- Once a step or a click has found the server not answering, the top bar shows SERVER NOT ANSWERING in red instead of
  LIVE. Until then the badge still says LIVE: steps 4 and 5 need no answer from the server and still run, so a stopped
  server first shows at the next step that does (step 6, for example). The page then asks the server every four
  seconds and the badge goes back to LIVE by itself once it answers. R, then Enter, while it is down clears nothing
  and says "The demo server is not answering. Check that start_demo.bat is still running, then try again."
- The closing scoreboard covers the three panes. Press Esc (or its "Close" button) to work in the panes again; the
  menu at the top right opens it again ("Closing scoreboard").
- Numbers the panel can read off the screen:
  - "11 score certificates" on the artifact, and the certificates stage in the middle pane reads "11 points: the
    application's own score plus 10 scored now (10 model calls)".
  - Vikram Rao, rejected by the hard FOIR clause, shows 48 model calls (1 + 38 + 9): counterfactuals and certificates
    are built for every rejection, policy rejections included.
  - Arjun Mehta's score shows as 1.000: the model's output to three decimals.
  - The "at decision" counter adds up every application of the session: 30 after Priya; 31, 32 and 80 after Arjun,
    Farah and Vikram. A refused application counts there too: the weak applicant of the what-if table costs 88 model
    calls (1 score, 80 counterfactual checks, 7 certificate points), so the counter reads 88 on a fresh story and 168
    after the story plus Arjun, Farah and Vikram.
- The 0.50 cap is the fictional bank's own credit policy. No RBI direction sets it.
- The officer's re-assessment in step 8 issues a new signed artifact. The case file says "New artifact <id> issued for
  the contested figures. The earlier record <old id> is not revoked in this demo." The earlier one still verifies and
  would still answer a contest. Say "a new signed artifact is issued", never "replaces" or "supersedes".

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
| Gate 2: obligation coverage | 47–48 | "If the obligation mapping is incomplete, assert_coverage raises. No partial artifact is ever released." |

If the panel wants more code, the longer route (six files) is in `../script/FINAL_QA_PREP.md`, "Code walkthrough route".
Its fifth row uses the command window you prepared (the full test run, `75 passed`) and the fast test command; its
sixth row is the box-certificate code in the submitted Phase-2 notebook, section 1.3, which is not in the code the demo
runs. These files belong to the submitted reference implementation: open them read-only and do not edit them.

## Examiner what-ifs you can take safely

All of these were run against the live system and have known outcomes. They change nothing in the story's claims: every
contest among them is answered with 0 model calls at contest.

How to enter one by hand: the safest moment is after step 12, during questions. Press R and confirm with Enter, press
Right-arrow three times (Priya's decision is back in about fifteen seconds), then on the phone click "Something else has
changed", type the new value into one field only, and click "Submit contest". The fields are Monthly income, Existing
EMIs, Requested EMI, CIBIL score and Time in current job.

Take what-ifs after step 12. A what-if typed after step 3 no longer disturbs the story's own steps, so if the panel
insists in the middle of the story, do it and carry on with Right-arrow.

For another what-if click "Back to the decision" and scroll the phone down to "Something else has changed". If a key
does nothing, the cursor is in a field or a list: click an empty part of the story rail and press the key again. R
clears every contest, including the approved one the zero-knowledge proof needs.

To reach the phone's home screen ("Apply for a personal loan"), click the back arrow at the top left of the phone; from
a contest result click "Back to the decision" first.

| The examiner asks | Type | Outcome | Why |
|---|---|---|---|
| "What if her income rises instead?" | Monthly income 74,400 | APPROVED from the artifact | Certificate lower bound 0.564, at or above 0.50 |
| "What if it rises a little less?" | Monthly income 70,000 | REJECTED from the artifact: "provably not enough" | Upper bound 0.340, below the review cutoff 0.40 |
| "What if she asks for a smaller loan?" | Requested EMI 8,400 | APPROVED from the artifact | It is one of the three counterfactuals |
| "What if she asks for a bigger loan?" | Requested EMI 18,000 | REJECTED by the hard clause, analytically | FOIR becomes 0.516, above the 0.50 cap |
| "What if she pays off only part of the bike loan?" | Existing EMIs 11,900 | ESCALATED | Bounds 0.142 to 0.455 straddle the review cutoff. The officer's full re-assessment then gives REJECTED (score 0.345) |
| "And a bit more than that?" | Existing EMIs 10,500 | ESCALATED | The officer's full re-assessment gives MANUAL REVIEW (score 0.408) |
| "What about something that is not a model feature?" | Tick "Something that is not on the form" (the purpose of the loan) | ESCALATED | The feature is outside the re-decidable region |
| "Show another applicant." | On the phone's home screen choose Arjun Mehta, then "Submit application" | APPROVED at decision time, 1 model call | An approval needs no counterfactuals or certificates |
| "Show one that needs a human at decision time." | Farah Qureshi | MANUAL REVIEW, score 0.480, lands in the work queue | The score is between the two cutoffs |
| "Show one rejected by policy." | Vikram Rao | REJECTED by the hard FOIR clause | FOIR 0.611, above the 0.50 cap |
| "Show a weak applicant." | On the phone's home screen choose "Someone else"; type income 40,000, EMIs 5,000, requested EMI 5,000, CIBIL 560, 10 months (the name can stay empty); "Submit application". Or choose Priya and change her CIBIL score to 600 | NO AUTOMATIC DECISION: the phone says "No automatic decision" and lists it with the chip "With an officer"; the middle pane shows the gate marked REFUSED and "No artifact issued"; the case is in the Work queue under "Needs a human"; 88 model calls at decision (1 score, 80 counterfactual checks, 7 certificate points) | No verified way back exists for this applicant, so the second gate (`assembler.py` line 48) refuses to issue an automatic rejection and a human decides. In the slice's evaluation this happened for 39 of 400 applications |
| "Is the zero-knowledge proof real?" | Needs an approved contest on Priya's artifact: do it straight after step 12 without restarting (press Esc to close the scoreboard), or after a restart press Right-arrow twice (steps 1 and 2), then click step 6 in the rail and press Right-arrow. Then: right pane, Auditor tab, click the header "Zero-knowledge proof (optional)", click "Build and verify the zero-knowledge proof" | Built and verified on the server in one to two seconds; the screen shows the times and about 138 KiB | Proves dominance without revealing the contested values |
| "Does it work for another product?" | Menu (top right), "Another product: credit-card limit" | A card-limit decision through the same pipeline | A second manifest, same code |

For the two escalated what-ifs, open the case in the Work queue and run the officer's full re-assessment in the case
file, exactly as step 8 does. Do not improvise other values in front of the panel unless you say first: "I have not
tried this one; the system will either prove it, escalate it, or refuse to decide automatically."

For the zero-knowledge proof the drop-down "Artifact under audit" must show Priya's rejected decision. On any other
artifact the section says "Available once a contest on this artifact has been approved from the artifact."

Do not open the "Raw API" address that the console window prints (`/v1/decide`) in front of the panel for a weak
applicant: the submitted slice's own endpoint answers that case with a server error. The demo page handles it; the
slice itself is not changed.

## The fallback ladder

All four rungs exist in this folder (checked when this package was built). Go down one rung at a time and do not go
back up during the review.

| Rung | What | Use it when (exact trigger) | Say while switching |
|---|---|---|---|
| 1. Live | `start_demo.bat`, the browser tab it opens (`http://127.0.0.1:8000/`) | The default | |
| 1a. Retry | Press Right-arrow again, or do the step by hand | A toast says "This step did not complete" or "could not be run automatically". If the toast says the earlier steps are needed, the highlight has moved back: press Right-arrow. | "I will repeat that step." |
| 1b. Restart | Press R and confirm with Enter, then Right-arrow from step 1 | The story is in a state you do not recognise, or a toast says "The demo server no longer has this story" | "I am restarting the story from the first step; it takes a few seconds." |
| 2. Offline replay | `offline\RegContest_Final_Demo_Offline.html` (the minimised second window) | The toast "The demo server is not answering" appears and a second Right-arrow does not move the story on (the toast stays on screen), or the top bar shows SERVER NOT ANSWERING, or the console window shows an error. Do not press F5 (it loses the page). | "The live server has stopped, so I am switching to a recording of the same run. Every value you will see is what the server returned when it was recorded; nothing is computed now, and the badge says REPLAY." |
| 3. Screencast | `backup\RegContest_Final_Demo_Screencast.mp4` (about three minutes, no sound) | The browser itself fails or screen sharing shows a blank browser | "I will play a recording of the live demo and narrate it." Then say the twelve cue lines over it; pause the video (Space) whenever you need to; the recording holds each step long enough to say its cue line. |
| 4. Backup slides | Deck Slides 25–36, one step per slide (Slide 24+n shows step n); the same pictures are in `backup\screenshots\` | No video playback, or less than three minutes left | "I will show the same twelve steps as pictures taken from the running system." |

Catching up in the replay: press Right-arrow once per step, without narrating, until you reach the step that failed
(about five seconds a step, about a minute for all twelve). Use the Right-arrow only, and do not click any control
in the replay: each recorded action can be played once per run. If a step answers "That action is not part of the
recorded run", press R, then Enter, and run the story again from step 1.

Rules for the offline replay: it contains the twelve steps, the three other applicants, one refused applicant, the
zero-knowledge proof and the card-limit use case, as recorded. The refused applicant replays only as "Someone else" with
the name left empty and exactly the five figures of the what-if table (40,000, 5,000, 5,000, 560, 10 months); Priya with
CIBIL 600 is not in the recording. Until step 12 has run, use the Right-arrow only. After step 12 each of those recorded extras can be shown once. Anything else
answers "That action is not part of the recorded run." Do not take hand-typed what-ifs in replay; say "that needs the
live system" and answer from the table above. In replay the page says so: the badge reads REPLAY, the scoreboard's left
column is titled "Recorded run", timings are marked "as recorded", and the cue of step 12 reads "Everything on the left
came from the recorded run of the real system." Read it as shown.

If the server dies during questions: "The server process has stopped. I can restart it in a few seconds, or answer from
the recording." Then double-click `start_demo.bat` again, read the address the console prints (it may be 8001 instead
of 8000), use the browser tab it opens, close the old tab and press F11; the story begins at step 1.

## What the demo does not show, and must not be claimed from it

- **The bank is fictional and the applicants are synthetic.** Nothing here is evidence about a real bank or real customers.
- **Evidence is declared, not verified.** The closure letter is a label on the contest. Document verification is outside the project.
- **Timings are live, single-process, on this laptop.** They are not throughput or production latency. The load-test
  figures on Slide 17 come from a separate run, and the sustained thirty-minute run was not executed.
- **Only monotone features of this product are re-decidable in the demo.** The slice uses score certificates. Box
  certificates, which lift the monotonicity requirement on the changed feature, belong to the Phase-2 four-dataset
  evaluation and are not in this demo.
- **The demo artifact is not the leakage-minimal one.** It carries raw scores and the two cutoffs. The leakage-minimal
  band artifact and the box certificates are in the Phase-2 harness (the submitted notebook), not in this demo.
- **The officer's new artifact does not revoke the old one.** Nothing links the two; the old one still verifies.
- **The factor list is indicative.** It comes from the slice's analytic scorer, not from an attribution of the tree
  ensemble, and nothing in the re-decision uses it. The three changes are what was verified against the model.
- **The 0.50 FOIR cap is the fictional bank's policy.** The demo does not claim that RBI sets it.
- **"5 of 5 mapped" is not regulatory approval.** The five obligations are this project's reading of RBI's
  grievance-redressal rules, and the labels 6.1 to 6.5 are the project's own (Q&A 54). One of the five, 6.4
  (retention), is declared by the slice rather than shown by a field, and the table marks it "declared".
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
