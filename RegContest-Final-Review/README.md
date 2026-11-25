# RegContest final review package

**RegContest: Contestability-by-Construction for Regulated Banking AI**
Vijay Hegde BK · PES2PGE24DS217 · Guide: Dr. Pulkit Dwivedi · M.Tech in Data Science and Artificial Intelligence, PES University

Everything needed for the final review of the whole project (Phase 1, January – June 2026, and Phase 2, May – October
2026), held in November 2026: a 30-minute online slot with a presentation, a live demonstration with a code
walkthrough, and questions.

## What the review needs, and where it is

| Need | File | Notes |
|---|---|---|
| The deck | [`deck/PES2PGE24DS217_Final_Review_PPT_PES.pptx`](deck/) | 40 slides: 23 main slides, then an appendix (demo backup pictures, theorems in full, RBI section 6 mapping, reproduce and run, provenance of every number) |
| The words to say | [`script/FINAL_PRESENTATION_SCRIPT.md`](script/FINAL_PRESENTATION_SCRIPT.md) | Slide by slide, timed; the demo cues; shorter versions; what not to say |
| The questions | [`script/FINAL_QA_PREP.md`](script/FINAL_QA_PREP.md) | 46 questions with answers and where to point; the code walkthrough route |
| The live demo | [`demo/start_demo.bat`](demo/) (Windows), `demo/start_demo.sh`, `demo/run_demo.py` | One story in twelve steps on the unmodified reference implementation |
| The run of show for the demo | [`demo/DEMO_PLAN.md`](demo/DEMO_PLAN.md) | Pre-flight checklists, the twelve steps, examiner what-ifs, the fallback ladder, the code walkthrough |
| If the live demo fails | `demo/offline/RegContest_Final_Demo_Offline.html`, `demo/backup/RegContest_Final_Demo_Screencast.mp4`, `demo/backup/screenshots/`, deck Slides 25–30 | Replay of a recorded run, a screencast, one picture per step |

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
    ├── server/                       the demo server (mounts the reference implementation)
    ├── ui/                           the story page; the twelve steps are in ui/js/rc.story.js
    ├── recordings/, offline/         a recorded run and the single-file offline replay
    ├── backup/                       screencast and one screenshot per step
    └── tools/, tests/                regeneration tools and tests (Node is needed only for these)
```

## The order of use on the day

1. **The day before.** `demo\start_demo.bat --check` must end with `ALL CHECKS PASSED - the demo is ready.` Rehearse once
   with a timer: slides, demo, code, slides. Follow the "day before" checklist in `demo/DEMO_PLAN.md`.
2. **30 minutes before.** Close everything else. Start `demo\start_demo.bat`, open the browser full screen (F11) at 100%
   zoom, run the story once, restart it (R). Open the offline replay in a second window. Open the two code files.
3. **Slides 1–15** from `script/FINAL_PRESENTATION_SCRIPT.md` (about 9 minutes).
4. **Live demo**, twelve presses of the Right-arrow key (6:30), then the **code walkthrough** (1:30).
5. **Slides 16–22** (about 4 minutes). Leave Slide 23 — References on screen.
6. **Questions** with `script/FINAL_QA_PREP.md` open on a second device. Use the appendix slides and the examiner
   what-ifs in `demo/DEMO_PLAN.md` when asked.

The script's time budget: slides 12:30, demo 6:30, code 1:30, close 0:30, questions 9:00.

## How the three parts stay consistent

- **Numbers.** Every figure on a slide comes from `deck/numbers.json`, which records the value, the evidence base, the
  source file and the JSON path. The builder stops if a figure id is missing. The script and the Q&A quote the same
  figures with the same rounding as the slides. To change a number, regenerate the snapshot
  (`deck/snapshot_numbers.py`), rebuild the deck, then search the two documents in `script/` for the old value.
- **Words and timings.** The presenter notes of the 23 main slides and their target times are taken by the deck builder
  from `script/FINAL_PRESENTATION_SCRIPT.md`. Change a sentence there, rebuild the deck, and the notes follow.
- **Story steps.** The twelve steps (id, title, cue line, target seconds) are defined once, in
  `demo/ui/js/rc.story.js`. The deck's backup slides parse them from that file; the script and the demo plan quote the
  cue lines exactly. If a cue line changes, update `script/FINAL_PRESENTATION_SCRIPT.md` ("Live demonstration") and the
  table in `demo/DEMO_PLAN.md`.
- **References between documents.** The script and the Q&A refer to slides as "Slide 9 — title" and to demo steps as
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
- Not done, and not claimed anywhere in this package: the expert-panel user study (pre-registered, not run), any
  deployment or integration in a bank, and the sustained thirty-minute load run. The paper manuscript is complete and
  not submitted.

## Three things only the student can do

1. **Rehearse with a timer.** The script fits the slot at about 140 words per minute, but only a spoken run shows where
   you slow down. Checkpoints: start the demo by 9:00, be back on Slide 16 by 17:00, finish by 21:00.
2. **Confirm the publication wording** on Slide 21 and in the script on the morning of the review. Today it reads:
   manuscript complete in Springer format, thirteen pages, not submitted. If that changes, change `PUBLICATION_STATUS`
   at the top of `deck/build_final_review_deck.js`, rebuild, and edit Slide 21 in the script and question 36 in the Q&A.
3. **Export a PDF of the deck from PowerPoint** (File, Export) and keep it beside the .pptx as a backup. Open the deck in
   PowerPoint on the presenting laptop at least once before the review: it was built and checked with LibreOffice, not
   with PowerPoint.
