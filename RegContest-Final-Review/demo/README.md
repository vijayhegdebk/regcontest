# RegContest final-review story demo

A guided, clickable demonstration of the M.Tech reference implementation
(`regcontest-vertical-slice/`, used unmodified). A fictional bank, Meridian Retail Bank,
rejects a synthetic applicant; she contests; the contest is re-decided from the signed
artifact with zero model calls, or escalated to a loan officer when the artifact cannot
prove the answer; an auditor then verifies the artifact without the model.

Everything on screen is produced by the real code at the moment it is shown. The bank and
the applicants are synthetic, evidence is declared and not verified, and timings are
single-process measurements on the machine that runs the demo.

## Start

| | Command (from this `demo` folder) |
|---|---|
| Windows | double-click `start_demo.bat`, or type `.\start_demo.bat` in a command window |
| Linux / macOS | `./start_demo.sh` |
| Any | `python run_demo.py` |

On Windows, to get a command window in this folder: open the folder in File Explorer, type
`cmd` in the address bar and press Enter. Write the command with `.\` in front
(`.\start_demo.bat --check`); that form works in cmd and in PowerShell.

The server starts on `http://127.0.0.1:8000/` and the browser opens the story. If port 8000
is busy the next free port up to 8024 is used and printed. Stop with Ctrl+C.

Options of `run_demo.py` (the launchers pass them through): `--check`, `--port N`,
`--no-browser`, `--host`.

**Before the review, run `.\start_demo.bat --check`.** It runs the whole story once in-process
(no browser, no port) and prints one PASS/FAIL line per check (ten), then either
`ALL CHECKS PASSED - the demo is ready.` or the number of failures. A healthy run looks like this:

```
RegContest - final review story demo
Python 3.x.y  (path of the interpreter)
Reference implementation: <path of regcontest-vertical-slice>
Model: xgboost-monotone   Signatures: ed25519

Self-check (the whole story, in-process):
  [PASS] credit model is the trained monotone XGBoost  -- xgboost-monotone
  [PASS] signatures are Ed25519  -- ed25519
  [PASS] decision issued with a signed artifact  -- ...
  ... (seven more [PASS] lines) ...

ALL CHECKS PASSED - the demo is ready.
```

The first two checks are about the Python environment. If one of them fails, the launcher
prints, after the check lines,

```
To fix the environment, run exactly this, then run the check again:
  "<path of the Python in use>" -m pip install xgboost
```

(or `... -m pip install cryptography`, or both lines), and ends with
`N CHECK(S) FAILED - fix the lines marked FAIL; if you cannot, present from the offline replay file.`

### Where the demo must be, and which Python it uses

The demo runs the project's own code, so it has to find `regcontest-vertical-slice`.

- **Place.** The folder `RegContest-Final-Review` belongs in the repository root, directly
  beside `regcontest-vertical-slice`. Take it from git (see the package `README.md`,
  "Getting it onto the laptop").
- **Search.** The launcher looks for `regcontest-vertical-slice` beside every folder above
  this one, nearest first. A folder unpacked one level too deep inside the repository
  (`RegContest-Final-Review\RegContest-Final-Review\demo`) therefore still works. A copy
  unpacked outside the repository does not. The line `Reference implementation:` shows
  which copy was found.
- **Override.** The environment variable `REGCONTEST_SLICE` (the full path of the
  `regcontest-vertical-slice` folder) is tried first.
- **Python.** If `regcontest-vertical-slice` has its own environment (`.venv`), the launcher
  starts itself again with that Python, whichever Python it was started with. It then
  prints `Using the reference implementation's own Python environment:` and the path, and
  the three header lines appear a second time. Without a `.venv` it uses the Python it was
  started with (`start_demo.bat` falls back to `python` on PATH).
- **Not found.** The launcher prints `Cannot find the reference implementation (the folder
  regcontest-vertical-slice).`, the places it tried, and what to do: move the folder into
  the repository or take it from git. The offline replay file still works meanwhile.

Requirements at demo time: Python 3.10 or later with `fastapi`, `uvicorn`, `pydantic`
(`regcontest-vertical-slice/requirements.txt`), and Chrome or Edge. For the demo to match
the script it also needs `xgboost` (the trained model) and `cryptography` (Ed25519
signatures): without them the server still starts, but the first two lines of the
self-check fail. `httpx` is needed only for the tests. Node is **not** needed on the day;
the Node tools below only regenerate the backups.

Present in full screen (F11) at 100% browser zoom. Keys: Right / Space / PageDown = next
step, Left / PageUp = back, 1 / 2 / 3 = focus a pane, N = presenter cue, H = story rail,
R = restart, ? = shortcuts, Esc = close a dialogue or the scoreboard. Keys do nothing while
the cursor is in a field or a list: click an empty part of the story rail first.

Use one tab only: the tab the launcher opens. Each newly opened tab of the live address
resets the server and so restarts the story for every tab.

## If the live demo cannot run: the fallback ladder

1. **Live**: `start_demo.bat`.
2. **Offline replay**: double-click `offline/RegContest_Final_Demo_Offline.html`. One file,
   no Python, no server, no network. It replays a recording of a real run
   (`recordings/session.json`) and shows an amber REPLAY badge with the date and commit of
   the recording. The twelve story steps, the three other applicants, one applicant for
   whom no artifact can be issued, the zero-knowledge proof and the credit-card-limit use
   case are in the recording. The refused applicant replays only as "Someone else" with the
   name left empty and exactly the figures 40,000 / 5,000 / 5,000 / CIBIL 560 / 10 months.
   Each recorded action can be played once per run; drive the story with the Right-arrow
   only. (A later step picked in the rail before the steps it needs have run uses up
   nothing: the page moves the highlight back and says "That step needs the earlier steps
   first".) An action that is not in the recording answers "That action is not part of the
   recorded run. To carry on, press R, then Enter, and run the story again with the
   Right-arrow only." and changes nothing. Nothing is computed in replay: every value
   shown is what the server returned during the recorded run. The page says so in replay:
   the scoreboard's left column is titled "Recorded run", timings are marked "as recorded",
   and the cue of step 12 reads "Everything on the left came from the recorded run of the
   real system."
3. **Screencast**: `backup/RegContest_Final_Demo_Screencast.mp4` (about three minutes,
   1600x900, no sound, captured from the live server). After each step the picture holds
   long enough to say that step's cue line, so the video can be narrated without pausing.
4. **Screenshots**: `backup/screenshots/step-01-meet.png` ... `step-12-close.png`, one per
   story step, taken after the step's animation has finished. The deck's backup Slides
   25–36 show the same pictures, one step per slide.

## What each folder contains

| Path | Contents |
|---|---|
| `run_demo.py`, `start_demo.bat`, `start_demo.sh` | Launchers. |
| `server/demo_server.py` | The demo API: a thin layer over the unmodified slice. It also mounts the slice's own `/v1` and `/v2` API on the same port. |
| `server/slice_locator.py` | Finds `regcontest-vertical-slice` and its `.venv` (standard library only). |
| `ui/` | The page: `index.html`, `app.css`, `js/rc.*.js`. Plain HTML, CSS and JavaScript; no build step, no external request. |
| `recordings/session.json` | Recording of one real run (request and response of every call, in order). |
| `offline/` | The single-file offline replay, generated from `ui/` and the recording. |
| `backup/` | Screencast and per-step screenshots. |
| `tools/` | Regeneration tools: `record_session.js`, `build_offline.py`, `capture.js`, `story_driver.js` (shared helpers). |
| `tests/` | `test_demo_server.py` (server), `test_slice_locator.py` (the launcher's search), `e2e_story.js` (browser, live or offline), `e2e_offline.js` (offline file). |

## The demo API

All routes are JSON on the same origin as the page.

| Route | Purpose |
|---|---|
| `GET /demo/api/bootstrap` | Bank, applicants, form fields, policy, model kind, build commit. |
| `POST /demo/api/apply` | Decide an application with the real pipeline; returns the decision, the signed artifact and the per-stage timings and model-call counts. When the assembler refuses to emit an artifact the answer is still HTTP 200, with `refused: true` and no decision (see below). |
| `POST /demo/api/contest` | Re-decide a contest from the stored artifact alone (`redecision.redecide`). Returns the five checks, the score bounds, `latency_ms` and `model_calls` (0). |
| `POST /demo/api/reassess` | Officer path: the full pipeline on the contested figures. This calls the model and issues a new artifact for those figures (`previous_decision_id` names the earlier decision). Nothing links the two artifacts and the earlier one is not revoked: it still verifies and would still answer a contest. Can also answer `refused: true`. |
| `POST /demo/api/verify` | Auditor checks: signature, derivation completeness, obligation coverage, Merkle root; with the measured model-call count (0). |
| `GET /demo/api/disclose/{decision_id}/{field}` | One field with its Merkle inclusion proof. |
| `POST /demo/api/verify-disclosure` | Verify a disclosed field against the signed root. |
| `GET` / `POST /demo/api/policy` | Read or change the FOIR cap; reports which issued artifacts became stale. |
| `POST /demo/api/zk` | Build and verify the zero-knowledge dominance proof on the server; returns a summary (times, size, result). |
| `GET /demo/api/evidence` | The committed evaluation numbers (`regcontest-vertical-slice/eval_results.json`) and the open gaps. |
| `POST /demo/api/reset` | Forget issued artifacts and restore the shipped policy. |
| `GET /demo/api/health` | Liveness. |
| `GET /demo/recording` | Serves `recordings/session.json` for `/?replay=1`. |
| `/v1/*`, `/v2/*` | The reference implementation's own API, unchanged. |

**The refusal outcome.** For some applications the model's outcome is a rejection but no
single change that would reverse it can be verified. The assembler's second gate
(`regcontest/assembler.py`, `generate_artifact()`) then refuses to emit an artifact. The
demo layer returns a refusal record: `refused: true`, a `refusal_id`, the `gate`
(`coverage` or `completeness`), the obligation labels left unmapped (`missing`), one plain
sentence (`reason`), the model's own outcome and score (`model_decision`, `score`), and
the stages that ran with their measured timings and model-call counts. Nothing is stored.
On the page the phone shows "No automatic decision" (and lists the application with the chip
"With an officer"), the middle pane shows the gate marked REFUSED and "No artifact issued",
and the application appears in the bank's Work queue under "Needs a human". The figures of
the demo plan's weak applicant cost 88 model calls (1 score, 80 counterfactual checks,
7 certificate points); they count under "at decision".
In the slice's committed evaluation this happened for 39 of 400 applications.
The slice's own raw endpoint `/v1/decide` answers the same input with a server error
(HTTP 500): a known defect of the submitted slice, which is not edited here.

Page parameters: `?fast=1` (no animation delays, for tests), `?notes=0` (cue hidden),
`?record=1` (keep every exchange for export), `?replay=1` (replay the recording through the
server).

## How the numbers on screen are measured

The demo adds measurement around the slice; it does not change what the slice computes.
All of it is in `server/demo_server.py`.

- **Model calls.** `_install_instrumentation()` replaces `MODEL.predict` (the slice's own
  model object, `regcontest.service._MODEL`) with `counted_predict`, which increments a
  counter and forwards the call unchanged. `run_pipeline()` and `run_contest()` zero the
  counter, run the real code and report the count. For the main applicant the count at
  decision time is 30 (1 score, 19 counterfactual checks, 10 certificate points). For a
  contest it is 0: `regcontest/redecision.py` does not import the model. The auditor's
  routes (`verify`, `verify-disclosure`, `zk`) report the same counter, so "Model invoked:
  no" in the Auditor tab is a counted value.
- **RegContest stage times.** The same function wraps ten slice functions with `timed()`,
  which records `time.perf_counter()` before and after each call and the model calls made
  inside it: `derivation.build`, `derivation.is_input_complete`, `counterfactual.generate`,
  `evidence.compose`, `certificates.generate`, `regulation.build_mapping`,
  `regulation.assert_coverage`, `zkp.commit_certificate_point`, `merkle.root`, `SIGNER.sign`.
- **Bank-stack stages** (intake, policy engine, credit model, decision rule) are reported
  from the agent trace that `flows.run_flow()` itself produces.
- **Request totals.** In `run_pipeline()`: `decision_ms` is the time of `flows.run_flow()`,
  `artifact_ms` the time of `assembler.generate_artifact()`, `total_ms` their sum.
- **Re-decision latency.** `latency_ms` is the value `redecision.redecide()` reports for
  its own run.
- **Zero-knowledge proof.** `prove_ms` and `verify_ms` are `time.perf_counter()` intervals
  around the slice's prove and verify functions in `/demo/api/zk`.
- `warm_up()` runs one throw-away decision at start-up, because the first XGBoost
  prediction in a process is much slower than the rest; its artifact is discarded.

These are live, single-process figures from the presenter's machine and vary from run to
run. The figures in the middle column of the closing scoreboard are different: they are
read from the committed evaluation result file and are labelled as such.

What the page words differently from the slice, without changing the artifact:

- Every policy clause, in the personal loan and in the credit-card-limit dialogue, is shown
  as "Bank credit policy · clause <id>"; for the FOIR cap "Bank credit policy · clause
  internal.credit.4.2.1". The slice's labels name RBI directions; the cap is the fictional
  bank's own policy.
- The middle pane's stage is labelled "Obligation mapping", and the certificates stage reads
  "11 points: the application's own score plus 10 scored now (10 model calls)".
- The factor list on the phone is headed "Indicative factors": it comes from the slice's
  analytic scorer, not from an attribution of the tree ensemble.
- The auditor's table has the caption "Obligations: 5 of 5 mapped to an artifact field" and
  the columns "Label", "Obligation", "Mapped to". It shows four ticks and the word
  "declared" for label 6.4 (retention, which the slice declares; this demo keeps artifacts in
  memory), and a note says that the labels 6.1 to 6.5 are the project's own.

## Regenerating the recording, the offline file, the screencast and the screenshots

Needed only for regeneration: Node 18 or later with Playwright and its Chromium, `ffmpeg`,
and optionally ImageMagick (`convert`) to shrink the PNG files. Start the live server first
(`python run_demo.py --no-browser --port 8000`), then, from this folder:

```
node tools/record_session.js        # -> recordings/session.json   (resets the server, runs the story and the extras)
python tools/build_offline.py       # -> offline/RegContest_Final_Demo_Offline.html
node tools/capture.js               # -> backup/screenshots/step-NN-<id>.png and backup/RegContest_Final_Demo_Screencast.mp4
```

- `record_session.js [baseUrl] [outFile]` opens `/?record=1&fast=1`, runs the twelve steps,
  then drives the extra explorations through the page with real clicks (the three other
  applicants, one applicant for whom no artifact can be issued, the zero-knowledge proof,
  the card-limit use case), and writes the recording only if every check passed.
  Recordings are not interchangeable with one another: decision ids are random, so a
  recording replays only its own run.
- `build_offline.py` uses the standard library only (Python 3.10+). It inlines everything
  `ui/index.html` references, embeds the recording as `window.RC_REPLAY`, and stops with
  `BUILD FAILED` if anything is left that the browser would have to fetch. Run it again
  after any change under `ui/` or to the recording.
- `capture.js [baseUrl] [--out=DIR] [--no-video] [--wpm=140] [--min-hold=2000]` runs the
  story at 1600x900 at normal speed. After each step it saves the screenshot and then
  holds the finished state long enough for the step's cue line to be said at 140 words a
  minute (never less than two seconds), so the screencast can be narrated without
  pausing. `--out=DIR` writes into another folder, to try the tool without touching
  `backup/`. The video is converted with ffmpeg to H.264 (yuv420p, no audio) and kept
  under 12 MB by lowering the frame rate and the quality if needed. The intermediate
  `.webm` goes to the system temporary folder and is deleted.

## Tests

```
python -m pytest tests -q -p no:cacheprovider     # server and launcher tests; the server tests need httpx
node tests/e2e_story.js                           # browser, against the live server on port 8000
node tests/e2e_story.js --extras                  # ... plus the other applicants, a refused applicant, zero-knowledge proof, second use case
node tests/e2e_offline.js                         # browser, against the offline file with the network off
```

`tests/test_slice_locator.py` covers the launcher's search for the reference
implementation (the normal place, one level too deep, the override, not found). It uses
the standard library only, so it runs on any machine.

`e2e_story.js` presses the real Next button twelve times and asserts the outcome of every
step; it fails on any console error, failed request, HTTP error or request to another
origin. It also checks the layout at several screen sizes, the express paths, a what-if
typed in the middle of the story, and the recovery messages. Given the offline file
(`node tests/e2e_story.js offline/RegContest_Final_Demo_Offline.html`) it runs the same
story assertions with the network off and fails on any request at all.
`e2e_offline.js` does that and then walks the file with the Right-arrow key, reloads in the
middle, restarts and plays the story again; it also fails if the replay claims to be live.

On a machine without `httpx` or Node (the presentation laptop), `.\start_demo.bat --check`
is the check to use.

## Troubleshooting

| Symptom | Cause and remedy |
|---|---|
| "Cannot find the reference implementation (the folder regcontest-vertical-slice)." | The folder `RegContest-Final-Review` is not inside the repository: usually a zip unpacked somewhere else. Take the folder from git inside your clone (package `README.md`, "Getting it onto the laptop"), or move it into the repository root beside `regcontest-vertical-slice`. A zip unpacked elsewhere does not work unless it sits inside the repository. Until then, present from `offline\RegContest_Final_Demo_Offline.html`. |
| "Cannot find the reference implementation at ...\RegContest-Final-Review\regcontest-vertical-slice" and "This demo must stay inside the RegContest repository" | This is the message of an older copy of the launcher, which looked in one place only. The folder was unpacked one level too deep. Delete or move that copy out of the repository and take the current one from git, as in the row above; the current launcher searches upward and says which copy it uses. |
| "Signatures: hmac" on the `Model:` line, or `[FAIL] signatures are Ed25519` | The package `cryptography` is missing, so the slice signs with its HMAC fallback and the page would say "hmac" where the slides say Ed25519. Run the `pip install cryptography` command that `--check` prints, then check again. |
| `[FAIL] credit model is the trained monotone XGBoost`, or "Note: 'xgboost' is not installed" | The slice falls back to its analytic scorer; scores, counterfactuals and model-call counts then differ from the storyline (score 0.142, 30 model calls). Run the `pip install xgboost` command that `--check` prints. |
| `ERROR collecting tests/test_v2.py` when running the slice's tests | The package `httpx` is missing; FastAPI's test client needs it, and pytest then runs nothing. In `regcontest-vertical-slice`: `.venv\Scripts\python.exe -m pip install httpx`, then `.venv\Scripts\python.exe -m pytest -q` (ends `75 passed`). The demo itself does not need httpx. |
| "Port 8000 is busy; using 8001 instead." | Another program (often an earlier demo window) holds the port. Use the printed address, or close the other window. `--port N` chooses a port. |
| "Missing packages: fastapi, ..." | The Python in use lacks the slice's requirements. Run the `pip install -r ...requirements.txt` line that the launcher prints, or create `regcontest-vertical-slice\.venv`; the launcher uses that environment when it exists. |
| `'python' is not recognized` | Python is not on PATH and there is no `regcontest-vertical-slice\.venv`. Install Python 3.10+ or create the virtual environment. |
| `start_demo.bat` "is not recognized" in PowerShell | PowerShell does not run a file from the current folder by its bare name. Type `.\start_demo.bat`. |
| Blank page or "The demo is not running yet" | The page was opened as a file (`ui/index.html`) or the server was not running when the page was opened. Start `start_demo.bat`, or open the offline replay file instead. |
| Toast "This step did not complete. Press Next to try it again, or do it by hand." | Live demo only: one call of the step failed and trying again can work. Press Right-arrow again; if the step fails a second time, go to the offline replay. The toast is not shown in the replay, nor when the server does not answer or has lost the story: those cases have their own message (rows below). |
| Top bar shows SERVER NOT ANSWERING (red) instead of LIVE, or the toast "The demo server is not answering. Check that start_demo.bat is still running, then try again." | The server process has stopped or its console window was closed. Do not press F5 (the page cannot load without the server). During the presentation switch to the offline replay. Otherwise start `start_demo.bat` again and use the tab it opens. The badge turns red only once a step or a click has tried to reach the server; steps 4 and 5 need no answer from it, so a stopped server first shows at the next step that does. From then on the page asks the server every four seconds and the badge goes back to LIVE by itself once it answers. R, then Enter, while the server is down clears nothing and shows the same toast. |
| Toast "The demo server no longer has this story: it was restarted, or the address was opened in a second tab. Press R, then Enter, to start again from step 1." | The live address was opened in a second tab or another browser (every newly opened tab resets the server), or the server was restarted. Close the other tab, then press R and Enter in the tab you present from. |
| Toast "The demo server was restarted, so the story starts again from step 1." | Shown after a reload (F5) when the server has lost its issued artifacts. Expected; carry on from step 1. |
| Toast "That step needs the earlier steps first. The highlight is back on step N: press Next." | A later step was clicked in the rail before the steps it needs had run. Press Right-arrow. |
| Windows Firewall prompt | The server listens on 127.0.0.1 only, so either answer works; "Cancel" is fine. |
| Layout cramped, panes scroll, cue clipped | Use full screen (F11) and 100% zoom (Ctrl+0). The layout was checked in full screen at 1280x720 (a full-HD laptop at 150% scaling), 1366x768, 1536x864 and 1920x1080; in a smaller window (not full screen) the cue scrolls. If the last line of the cue at step 2 is still cut, press Ctrl+minus once. |
| A key does nothing | The cursor is in a field or a list. Click an empty part of the story rail and press the key again. |
| Step 9 leaves the amber policy chip on | The story restores the cap itself when the next step runs; if it was changed by hand, press "Restore 0.50" on the Policy desk or use Restart story (R). |
| Numbers differ slightly from the screenshots | Timings are measured live; decision ids are random per run. Decisions, scores and model-call counts do not change. |
| Offline file: "That action is not part of the recorded run. To carry on, press R, then Enter, and run the story again with the Right-arrow only." | Replay can only answer what was recorded, and each recorded action once per run. Do what it says. A hand-typed what-if needs the live system; in the replay answer it from the what-if table of `DEMO_PLAN.md`. |

## Not shown, because it does not exist

The expert-panel user study, any integration with a real bank and the sustained
30-minute load run have not been done. The closing scoreboard says so on screen.
The demo artifact carries raw scores and the two cutoffs; the leakage-minimal band
artifact and the box certificates of the Phase-2 report are in the Phase-2 harness (the
submitted notebook), not in this demo.
