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
| Windows | double-click `start_demo.bat` |
| Linux / macOS | `./start_demo.sh` |
| Any | `python run_demo.py` with the Python that has the slice's requirements installed |

The server starts on `http://127.0.0.1:8000/` and the browser opens the story. If port 8000
is busy the next free port up to 8024 is used and printed. Stop with Ctrl+C.

Options of `run_demo.py` (the launchers pass them through): `--check`, `--port N`,
`--no-browser`, `--host`.

**Before the review, run `start_demo.bat --check`.** It runs the whole story once in-process
(no browser, no port) and prints one PASS/FAIL line per step, then either
`ALL CHECKS PASSED - the demo is ready.` or the number of failures.

Requirements at demo time: Python 3.10 or later with `fastapi`, `uvicorn`, `pydantic`
(`regcontest-vertical-slice/requirements.txt`), and Chrome or Edge. `xgboost` and
`cryptography` are optional (see Troubleshooting). Node is **not** needed on the day; the
Node tools below only regenerate the backups.

Present in full screen (F11) at 100% browser zoom. Keys: Right / Space / PageDown = next
step, Left / PageUp = back, 1 / 2 / 3 = focus a pane, N = presenter cue, H = story rail,
R = restart, ? = shortcuts.

## If the live demo cannot run: the fallback ladder

1. **Live**: `start_demo.bat`.
2. **Offline replay**: double-click `offline/RegContest_Final_Demo_Offline.html`. One file,
   no Python, no server, no network. It replays a recording of a real run
   (`recordings/session.json`) and shows an amber REPLAY badge with the date and commit of
   the recording. The twelve story steps, the three other applicants, the zero-knowledge
   proof and the credit-card-limit use case are in the recording. Any other action answers
   "That action is not part of the recorded run." and changes nothing. Nothing is computed
   in replay: every value shown is what the server returned during the recorded run.
3. **Screencast**: `backup/RegContest_Final_Demo_Screencast.mp4` (1600x900, about 110 s, no
   sound, captured from the live server).
4. **Screenshots**: `backup/screenshots/step-01-meet.png` ... `step-12-close.png`, one per
   story step, taken after the step's animation has finished.

## What each folder contains

| Path | Contents |
|---|---|
| `run_demo.py`, `start_demo.bat`, `start_demo.sh` | Launchers. |
| `server/demo_server.py` | The demo API: a thin layer over the unmodified slice. It also mounts the slice's own `/v1` and `/v2` API on the same port. |
| `ui/` | The page: `index.html`, `app.css`, `js/rc.*.js`. Plain HTML, CSS and JavaScript; no build step, no external request. |
| `recordings/session.json` | Recording of one real run (request and response of every call, in order). |
| `offline/` | The single-file offline replay, generated from `ui/` and the recording. |
| `backup/` | Screencast and per-step screenshots. |
| `tools/` | Regeneration tools: `record_session.js`, `build_offline.py`, `capture.js`, `story_driver.js` (shared helpers). |
| `tests/` | `test_demo_server.py` (server), `e2e_story.js` (browser, live or offline), `e2e_offline.js` (offline file). |

## The demo API

All routes are JSON on the same origin as the page.

| Route | Purpose |
|---|---|
| `GET /demo/api/bootstrap` | Bank, applicants, form fields, policy, model kind, build commit. |
| `POST /demo/api/apply` | Decide an application with the real pipeline; returns the decision, the signed artifact and the per-stage timings and model-call counts. |
| `POST /demo/api/contest` | Re-decide a contest from the stored artifact alone (`redecision.redecide`). Returns the five checks, the score bounds, `latency_ms` and `model_calls` (0). |
| `POST /demo/api/reassess` | Officer path: the full pipeline on the contested figures. This calls the model and issues a superseding artifact. |
| `POST /demo/api/verify` | Auditor checks: signature, derivation completeness, RBI section-6 coverage, Merkle root. |
| `GET /demo/api/disclose/{decision_id}/{field}` | One field with its Merkle inclusion proof. |
| `POST /demo/api/verify-disclosure` | Verify a disclosed field against the signed root. |
| `GET` / `POST /demo/api/policy` | Read or change the FOIR cap; reports which issued artifacts became stale. |
| `POST /demo/api/zk` | Build and verify the zero-knowledge dominance proof on the server; returns a summary (times, size, result). |
| `GET /demo/api/evidence` | The committed evaluation numbers (`regcontest-vertical-slice/eval_results.json`) and the open gaps. |
| `POST /demo/api/reset` | Forget issued artifacts and restore the shipped policy. |
| `GET /demo/api/health` | Liveness. |
| `GET /demo/recording` | Serves `recordings/session.json` for `/?replay=1`. |
| `/v1/*`, `/v2/*` | The reference implementation's own API, unchanged. |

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
  contest it is 0: `regcontest/redecision.py` does not import the model.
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
  then drives the extra explorations through the page with real clicks, and writes the
  recording only if every check passed. Recordings are not interchangeable with one
  another: decision ids are random, so a recording replays only its own run.
- `build_offline.py` uses the standard library only (Python 3.10+). It inlines everything
  `ui/index.html` references, embeds the recording as `window.RC_REPLAY`, and stops with
  `BUILD FAILED` if anything is left that the browser would have to fetch. Run it again
  after any change under `ui/` or to the recording.
- `capture.js [baseUrl] [--no-video] [--hold=ms]` runs the story at 1600x900 at normal
  speed. The video is encoded with libx264 at crf 26; if the result is over about 8 MiB it
  is re-encoded at 15 frames a second and then at crf 30. The intermediate `.webm` goes to
  the system temporary folder and is deleted.

## Tests

```
python -m pytest tests -q -p no:cacheprovider     # server tests; need pytest and httpx
node tests/e2e_story.js                           # browser, against the live server on port 8000
node tests/e2e_story.js --extras                  # ... plus the other applicants, zero-knowledge proof, second use case
node tests/e2e_offline.js                         # browser, against the offline file with the network off
```

`e2e_story.js` presses the real Next button twelve times and asserts the outcome of every
step; it fails on any console error, failed request, HTTP error or request to another
origin. Given the offline file (`node tests/e2e_story.js offline/RegContest_Final_Demo_Offline.html`)
it runs the same assertions with the network off and fails on any request at all.
`e2e_offline.js` does that and then walks the file with the Right-arrow key, reloads in the
middle, restarts and plays the story again.

On a machine without `httpx` or Node (the presentation laptop), `start_demo.bat --check`
is the check to use.

## Troubleshooting

| Symptom | Cause and remedy |
|---|---|
| "Port 8000 is busy; using 8001 instead." | Another program (often an earlier demo window) holds the port. Use the printed address, or close the other window. `--port N` chooses a port. |
| "Missing packages: fastapi, ..." | The Python in use lacks the slice's requirements. Run the `pip install -r ...requirements.txt` line that the launcher prints, or create `regcontest-vertical-slice\.venv`; `start_demo.bat` prefers that environment when it exists. |
| `'python' is not recognized` | Python is not on PATH and there is no `regcontest-vertical-slice\.venv`. Install Python 3.10+ or create the virtual environment. |
| Blank page or "The demo is not running yet" | The page was opened as a file (`ui/index.html`) or the server has stopped. Start `start_demo.bat`, or open the offline replay file instead. |
| Toast "The demo server was restarted, so the story starts again from step 1." | The server lost its issued artifacts (it was restarted). Expected; carry on from step 1. |
| "Note: 'xgboost' is not installed" at start-up | The slice falls back to its analytic scorer. The demo still runs, but scores, counterfactuals and model-call counts may differ from the storyline (score 0.142, 30 model calls). Install `xgboost` to match the script. |
| "Note: 'cryptography' is not installed" | Signatures use the HMAC fallback instead of Ed25519; the story is otherwise unchanged. |
| Windows Firewall prompt | The server listens on 127.0.0.1 only, so either answer works; "Cancel" is fine. |
| Layout cramped, panes scroll, cue clipped | Use full screen (F11) and 100% zoom (Ctrl+0). The layout targets 1366x768 and larger. |
| Step 9 leaves the amber policy chip on | The story restores the cap itself; if it was changed by hand, press "Restore 0.50" on the Policy desk or use Restart story (R). |
| Numbers differ slightly from the screenshots | Timings are measured live; decision ids are random per run. Decisions, scores and model-call counts do not change. |
| Offline file: "That action is not part of the recorded run." | Replay can only answer what was recorded. Use the live demo to explore freely. |

## Not shown, because it does not exist

The expert-panel user study, any integration with a real bank and the sustained
30-minute load run have not been done. The closing scoreboard says so on screen.
