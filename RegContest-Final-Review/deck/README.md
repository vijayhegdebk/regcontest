# Final review deck (whole project: Phase 1 + Phase 2)

| File | What it is |
|---|---|
| `PES2PGE24DS217_Final_Review_PPT_PES.pptx` | The deck: 23 main slides, then a backup appendix |
| `build_final_review_deck.js` | The builder (pptxgenjs 3.12, `LAYOUT_WIDE`); self-contained |
| `numbers.json` | Every measured figure the deck shows, with its source file and key |
| `snapshot_numbers.py` | Reads the committed result files and writes `numbers.json` |
| `slide_index.json` | Written by the builder: `n, id, title, section, pes_heading, seconds, notes, body_words, notes_words, notes_from_script, appendix` per slide |
| `assets/` | PES logo (word mark, top-right on every slide; on a white plate on the three dark slides) |

## Rebuild

From anywhere inside the repository (Node 22, `pptxgenjs` installed at the repo root):

```
python RegContest-Final-Review/deck/snapshot_numbers.py     # only when a result file changed
node   RegContest-Final-Review/deck/build_final_review_deck.js
```

The builder prints one line per slide (seconds, body words, notes words) and flags a main slide with more
than 70 body words or whose notes were not taken from the speaker script. It stops with an error if a
figure id is missing from `numbers.json` or if any text is set under 12 pt.

## Presenter notes and timings come from the speaker script

`../script/FINAL_PRESENTATION_SCRIPT.md` is the single source for what is said. For every block
`## Slide N — Title (m:ss)` in it, the builder uses the quoted text as the presenter notes of slide N
(the bold sentence is marked `>>`) and the time in the heading as the slide's target in
`slide_index.json`. So: change the words in the script, then rebuild the deck. The notes written inside
the builder are only the fallback for slides the script does not cover (the appendix).

## Where the numbers come from

Nothing measured is typed into the builder. Each figure is read with `N("<id>")` from `numbers.json`, which
records the value, its evidence base, the repo-relative source file and the key inside it. Two evidence
bases are kept apart and labelled on every slide that shows numbers:

- **Vertical slice**: `regcontest-vertical-slice/eval_results.json`, `eval_recourse_results.json`,
  `data/model_comparison_*.json`, `data/fidelity_results.json` (synthetic applicants, single process; this
  is what the live demo runs).
- **Four-dataset battery**: values copied from `ieee/experiments/*.json` (read-only, separate track).
  `snapshot_numbers.py` is the only file that reads `ieee/`; the builder never does.

The last appendix slides ("Where every number comes from") are generated from the snapshot and list only
the figures the deck uses, on the slides or in the speaker notes.

Numerals that are not measurements are written directly: dates, slide timings, the configured cutoffs
(0.40 review, 0.50 approve), citation identifiers and counts of things drawn. The demo backup slides quote
the demo's own step texts from `../demo/ui/js/rc.story.js`; values in those texts and in the screenshots
were measured live when the screenshots were taken.

## What to edit by hand

The constants at the top of `build_final_review_deck.js`:

- identity strings (`TITLE_LINE_1/2`, `STUDENT`, `SRN`, `GUIDE`, `PROGRAMME`, `UNIVERSITY`)
- `REVIEW_DATE`
- `PUBLICATION_STATUS` (today: manuscript complete, Springer format, 13 pages; not submitted; no acceptance
  claimed). Change it only when the facts change.
- `DEMO_URL`

Slide text lives in the numbered blocks below the constants, one block per slide; what is said on a main
slide lives in the speaker script (see above). Edit, then rebuild; do not edit the `.pptx` by hand,
because the next rebuild overwrites it.

## Demo screenshots (backup slides)

If `../demo/backup/screenshots/step-NN-<id>.png` files exist, the builder adds six backup slides (two
story steps per slide) and puts step 6 on the demonstration slide. If the folder is empty it emits no
backup slides and prints a warning. Rebuild after new screenshots are taken; nothing else needs changing.

## Fonts

Georgia (headings, numerals), Calibri (body) and Consolas (code). These are standard on Windows, so the
deck looks as intended in PowerPoint. LibreOffice substitutes metric-compatible fonts (Gelasio, Carlito,
DejaVu Sans Mono), so a LibreOffice render is close but not identical.

## Checking a build

```
soffice --headless --convert-to pdf --outdir <scratch> RegContest-Final-Review/deck/PES2PGE24DS217_Final_Review_PPT_PES.pptx
pdftoppm -r 80 -png <scratch>/PES2PGE24DS217_Final_Review_PPT_PES.pdf <scratch>/s
```

Look at every slide image after a change. Charts are native PowerPoint charts and stay editable.
