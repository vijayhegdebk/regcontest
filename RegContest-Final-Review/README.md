# RegContest final review package

**RegContest: Contestability-by-Construction for Regulated Banking AI**
Vijay Hegde BK · PES2PGE24DS217 · Guide: Dr. Pulkit Dwivedi · M.Tech in Data Science and Artificial Intelligence, PES University

Everything needed for the final review of the whole project (Phase 1, January – June 2026, and Phase 2, May – October
2026): a 30-minute online slot with a presentation, a live demonstration with a code walkthrough, and questions.

## What the review needs, and where it is

| Need | File | Notes |
|---|---|---|
| The deck | [`deck/PES2PGE24DS217_Final_Review_PPT_PES.pptx`](deck/) | 23 main slides and an appendix (demo backup pictures, theorems in full, RBI grievance-redressal mapping, reproduce and run, provenance of every number) |
| The words to say | [`script/FINAL_PRESENTATION_SCRIPT.md`](script/FINAL_PRESENTATION_SCRIPT.md) | Slide by slide, timed; the demo cues; shorter versions; what not to say |
| The questions | [`script/FINAL_QA_PREP.md`](script/FINAL_QA_PREP.md) | 61 questions with answers and where to point; the code walkthrough route |
| The live demo | [`demo/start_demo.bat`](demo/) (Windows), `demo/start_demo.sh`, `demo/run_demo.py` | One story in twelve steps on the unmodified reference implementation |
| The run of show for the demo | [`demo/DEMO_PLAN.md`](demo/DEMO_PLAN.md) | Pre-flight checklists, the twelve steps, examiner what-ifs, the fallback ladder, the code walkthrough |
| If the live demo fails | `demo/offline/RegContest_Final_Demo_Offline.html`, `demo/backup/RegContest_Final_Demo_Screencast.mp4`, `demo/backup/screenshots/`, deck backup Slides 25–36 | Replay of a recorded run, a screencast, one picture per step |

## Getting it onto the laptop

The demo runs the project's own code, so this folder must sit in the repository root, directly beside
`regcontest-vertical-slice`:

```
<your clone of the regcontest repository>\
├── regcontest-vertical-slice\
└── RegContest-Final-Review\
    └── demo\start_demo.bat
```

Take it from git, in a command window opened in your clone of the repository:

```
git fetch origin final-review-deck-and-demo
git checkout final-review-deck-and-demo
```

Later, to get an updated version: `git pull`.

- Do not unpack a zip into another place. A copy outside the repository cannot find `regcontest-vertical-slice`, and
  the launcher stops with "Cannot find the reference implementation".
- If an unpacked copy of `RegContest-Final-Review` is already inside the clone, move it out of the repository first,
  so that git can write the real folder.
- The first command to run is `.\demo\start_demo.bat --check`, in a command window opened in the folder
  `RegContest-Final-Review` (open the folder in File Explorer, type `cmd` in the address bar, press Enter; the form with
  `.\` works in cmd and in PowerShell). It prints which copy of the reference implementation it uses and must end with
  `ALL CHECKS PASSED - the demo is ready.`

## Folder map

```
RegContest-Final-Review/
├── README.md                     this file
├── deck/
│   ├── PES2PGE24DS217_Final_Review_PPT_PES.pptx
│   ├── build_final_review_deck.js    builds the deck (pptxgenjs); editable constants at the top
│   ├── numbers.json                  every figure used, with its source file and JSON path
│   ├── snapshot_numbers.py           regenerates numbers.json from the committed result files
│   ├── slide_index.json              slide number, title, target seconds and notes for every slide
│   └── README.md
├── script/
│   ├── FINAL_PRESENTATION_SCRIPT.md
│   └── FINAL_QA_PREP.md
└── demo/
    ├── DEMO_PLAN.md
    ├── README.md                     how the demo is built, its API, troubleshooting
    ├── start_demo.bat, start_demo.sh, run_demo.py
    ├── server/                       demo_server.py (mounts the reference implementation) and
    │                                 slice_locator.py (finds regcontest-vertical-slice and its Python)
    ├── ui/                           the story page; the twelve steps are in ui/js/rc.story.js
    ├── recordings/, offline/         a recorded run and the single-file offline replay
    ├── backup/                       screencast and one screenshot per step
    └── tools/, tests/                regeneration tools and tests (Node is needed for these and for rebuilding the deck)
```

## The order of use on the day

1. **The day before.** `.\demo\start_demo.bat --check` must end with `ALL CHECKS PASSED - the demo is ready.` Rehearse once
   with a timer: slides, demo, code, slides. Follow the "day before" checklist in `demo/DEMO_PLAN.md`.
2. **30 minutes before.** Close everything else. Double-click `demo\start_demo.bat` and use the browser tab it opens, full
   screen (F11); run the story once, restart it (R, then Enter). Open the offline replay in a second window. Open the two
   code files, the report PDF, the manuscript PDF and the Phase-2 notebook, as listed in `demo/DEMO_PLAN.md`.
3. **Slides 1–15** from `script/FINAL_PRESENTATION_SCRIPT.md` (about 9 minutes).
4. **Live demo**, twelve presses of the Right-arrow key (6:30), then the **code walkthrough** (1:30).
5. **Slides 16–22** (about 4 minutes). Leave Slide 23 — References on screen.
6. **Questions** with `script/FINAL_QA_PREP.md` open on a second device. Use the appendix slides and the examiner
   what-ifs in `demo/DEMO_PLAN.md` when asked.

The script's time budget: slides 12:30, demo 6:30, code 1:30, close 0:30, questions 9:00. There is no slack inside the
21 minutes: joining and window switches come out of the time for questions.

## How the three parts stay consistent

- **Numbers.** Every figure on a slide comes from `deck/numbers.json`, which records the value, the evidence base, the
  source file and the JSON path. The builder stops if a figure id is missing. The script and the Q&A quote the same
  figures with the same rounding as the slides. To change a number, regenerate the snapshot
  (`deck/snapshot_numbers.py`), rebuild the deck, then search the two documents in `script/` for the old value.
- **Words and timings.** The presenter notes of the 23 main slides and their target times are taken by the deck builder
  from `script/FINAL_PRESENTATION_SCRIPT.md`. Change a sentence there, rebuild the deck, and the notes follow.
- **Without Node.** Rebuilding the deck needs Node, which the presenting laptop does not have. On that laptop edit the
  .pptx directly in PowerPoint (the slide text and the notes pane), and repeat the same change in the script or in
  `deck/build_final_review_deck.js` later, before any rebuild; otherwise the rebuild undoes it.
- **Date.** The slide footers carry no date. The month of the review is one text box on Slide 1; change it there by
  hand if the slot falls in another month.
- **Story steps.** The twelve steps (id, title, cue line, target seconds) are defined once, in
  `demo/ui/js/rc.story.js`. The deck's backup slides parse them from that file; the script and the demo plan quote the
  cue lines exactly. If a cue line changes, update `script/FINAL_PRESENTATION_SCRIPT.md` ("Live demonstration") and the
  table in `demo/DEMO_PLAN.md`.
- **References between documents.** The script and the Q&A refer to slides as "Slide 9 — Architecture: Phase 1 + Phase 2" and to demo steps as
  "Step 6 — redecide", using the titles in `deck/slide_index.json`. If slides are renumbered, search for "Slide " in
  `script/` and `demo/DEMO_PLAN.md`.
- **Live values.** Figures that the demo shows live (30 model calls at decision, 0 at contest, 0.142, 0.525, 0.895) are
  deterministic for the shipped model and policy. Timings vary by run and are always spoken as "about".

## Track note

This folder belongs to the **M.Tech thesis track**. Nothing here imports code from `ieee/`.

- The demo runs on the unmodified `regcontest-vertical-slice/`, the submitted reference implementation; this package does
  not change it.
- Two evidence bases are quoted and always named: the **vertical slice** (synthetic Indian retail applicants, single
  process; result files inside `regcontest-vertical-slice/` and `data/`) and the **four-dataset battery** of the Phase-2
  report (UCI German Credit, FICO HELOC, UCI Taiwan Default and a disclosed synthetic condition). The four-dataset
  figures are copied into `deck/numbers.json` with their source path recorded; the result files themselves are read-only.
- The demo and the code walkthrough run the vertical slice. Box certificates, band certificates and the four-dataset
  results belong to the Phase-2 harness, whose code is in the submitted Phase-2 notebook.
- The package states plainly where the submitted Phase-2 deck and report say something different from today's
  material (Q&A section K: the test counts, the 72.94% to 17.89% figure, "4×", zero-knowledge, raw-score certificates,
  Phase 1 or Phase 2, other figures). Nothing in the submitted bundles was changed.
- Not done, and not claimed anywhere in this package: the expert-panel user study (protocol fixed in advance in the
  report, Appendix E; not run), any deployment or integration in a bank, and the sustained thirty-minute load run. The
  paper manuscript is complete and not submitted.

## Things only you can do before the review

1. **Read two short RBI texts and correct Q&A 54 if needed.** The Guidelines on Digital Lending of 2 September 2022,
   paragraph 6, and the Reserve Bank of India (Digital Lending) Directions of 8 May 2025, paragraph 11. The labels
   6.1–6.5 on the earlier slides were not RBI's paragraph numbers. The new wording in this package was checked against
   copies of the circular, not on the RBI web site, so read both texts yourself and correct the answer if your reading
   differs.
2. **Decide about publication.** The guideline lists publication proof for this review, and today there is none: the
   manuscript is complete in Springer format, thirteen pages, and not submitted. Only you can decide whether to submit
   or post a preprint first. If the status changes, change Slide 21 (in PowerPoint; and `PUBLICATION_STATUS` at the top
   of `deck/build_final_review_deck.js` for a later rebuild), the Slide 21 block of the script and Q&A 36.
3. **Ask your guide three things.** Whether this deck must be uploaded or sent to the panel before the slot (the
   16-slide deck in `RegContest-Phase2-ESA-Submission/` is the one on record). Whether a Phase-2 ESA template exists
   and this layout is acceptable. Whether the report is signed, and where it stands (Q&A 57).
4. **Fill in the lines marked "You must fill this in"** in `script/FINAL_QA_PREP.md`: questions 36, 47, 52, 54, 56
   and 57.
5. **Prepare the laptop.** Install `httpx` and `cryptography` into the Python environment of
   `regcontest-vertical-slice` if they are missing, then run the checks of `demo/DEMO_PLAN.md`, "The day before",
   including the full test run (`75 passed`).
6. **Rehearse with a timer.** The script fits the slot at about 140 words per minute, but only a spoken run shows where
   you slow down. Checkpoints: start the demo by 9:00, be back on Slide 16 by 17:00, finish by 21:00. Rehearse once in
   the meeting tool with a second device, and check there that the panel sees the slide only, without your notes.
7. **Open the deck in PowerPoint, check it, and export a PDF beside it** (File, Export). The deck was built and checked
   with LibreOffice, not with PowerPoint, so open it on the presenting laptop at least once before the review.
