# Final review deck (whole project: Phase 1 + Phase 2)

| File | What it is |
|---|---|
| `PES2PGE24DS217_Final_Review_PPT_PES.pptx` | The deck: 23 main slides and an appendix |
| `build_final_review_deck.js` | The builder (pptxgenjs 3.12, `LAYOUT_WIDE`); self-contained |
| `numbers.json` | Every measured figure the deck shows, with its source file and key |
| `snapshot_numbers.py` | Reads the committed result files and writes `numbers.json` |
| `slide_index.json` | Written by the builder: `n, id, title, section, pes_heading, seconds, notes, body_words, notes_words, notes_from_script, appendix` per slide |
| `assets/` | PES logo (word mark, top-right on every slide; on a white plate on the three dark slides) |

## Layout of the deck

Slides 1 to 23 are the main deck. The appendix follows:

| Slides | Content |
|---|---|
| 24 | Backup (divider) |
| 25 to 36 | Demo backup, one story step per slide: Slide 24 + n shows step n, with the full screenshot, the actor, the step number and the cue line |
| 37 | Theorems in full |
| 38 | RBI grievance-redressal mapping |
| 39 | Reproduce and run |
| 40 onwards | Where every number comes from (several pages, generated from the snapshot) |

## Rebuild

From anywhere inside the repository:

```
python RegContest-Final-Review/deck/snapshot_numbers.py     # only when a result file changed
node   RegContest-Final-Review/deck/build_final_review_deck.js
```

The build tools are not needed to present. If you want them: Node 18 or newer (this deck was built with
Node 22), then `npm install` once in the repository root; `package.json` there already lists `pptxgenjs`.
The snapshot script needs only Python 3.10 or newer, standard library.

The builder prints one line per slide (seconds, body words, notes words) and flags a main slide with more
than 70 body words or whose notes were not taken from the speaker script. It stops with an error if a
figure id is missing from `numbers.json` or if any text is set under 12 pt.

Three main slides are over 70 body words on purpose: Slide 6 (the six Phase-2 items and where each runs),
Slide 11 (the fourth bullet and the longer caption) and Slide 20 (the six limits in full sentences).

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
  The timing, load-test and card-limit figures of this base were measured on **synthetic applications** in
  the same Phase-2 code base, not on German / HELOC / Taiwan. Those entries carry
  `"population": "synthetic applications"`; the slides label them "Four-dataset harness · synthetic
  applications" and the provenance table shows their base as `harness`.

The last appendix slides ("Where every number comes from") are generated from the snapshot and list only
the figures the deck uses, on the slides or in the builder's notes.

Entries added in the audit fix pass (all read or derived by the script; none is typed):

| Entry | What it is |
|---|---|
| `slice.decisions.applications`, `slice.decisions.refused_share_of_rejections_pct` | 400 applications in the slice evaluation; 39 refused is 15.2% of the would-be rejections. "Refused" means the model's outcome was a rejection but no counterfactual was found, so the emission gate declined to issue an artifact |
| `slice.train.n`, `.n_train`, `.n_test` | The training draw of the shipped slice model, read from `scripts/train_xgb.py` (8,000 = 6,400 train + 1,600 held out) |
| `battery.<dataset>.selfint.bandbox_pct`, `battery.real.selfint.bandbox_min_pct` / `_max_pct` | Escalation on the self-interested battery, band + box artifact |
| `battery.<dataset>.random.witness_pct`, `.cert_pct`, `.bandbox_pct`, `battery.real.random.bandbox_min_pct` / `_max_pct` | Escalation on the random battery: Phase-1 witness mode, score certificates, band + box artifact |
| `battery.<dataset>.extraction.fidelity_raw_pct`, `.fidelity_band_pct`, `.fidelity_oracle_pct` | Surrogate fidelity from leaked raw-score certificates, from band certificates, and from the same number of direct queries |
| `battery.counted_cells`, `battery.sweep_evaluations`, `battery.automatic_answers`, `battery.sweep_share_pct`, `battery.automatic_share_pct` | What the 309,600 tested evaluations are made of. The sweep and the automatic answers are recomputed from the per-seed cells of `results.json`; the script stops if those cells do not add up to the file's own total |
| `battery.timing.cf_search_p50_ms` | Median of the counterfactual search in the four-dataset harness (still on the decision path) |
| `card.refused` | Card-limit applications that got no artifact |

The share of mixed contests that touch a non-monotone feature is the existing entry
`battery.<dataset>.non_mu_share_pct`. For HELOC the file holds 56.25 and the Phase-2 report prints 56.2;
quote 56.2.

The snapshot's `commit` field names the last commit that changed a source file, not the current HEAD.

Numerals that are not measurements are written directly: dates, slide timings, the configured cutoffs
(0.40 review, 0.50 approve), citation identifiers, the 30 days and the years on the mapping slide, and
counts of things drawn. The demo backup slides quote the demo's own cue lines from
`../demo/ui/js/rc.story.js`; values in those lines and in the screenshots were measured when the
screenshots were taken.

## What to edit by hand

The constants at the top of `build_final_review_deck.js`:

- identity strings (`TITLE_LINE_1/2`, `STUDENT`, `SRN`, `GUIDE`, `PROGRAMME`, `UNIVERSITY`)
- `REVIEW_DATE`
- `PUBLICATION_STATUS` (today: manuscript complete, Springer format, 13 pages; not submitted; no acceptance
  claimed). Change it only when the facts change.
- `DEMO_URL`

Slide text lives in the numbered blocks below the constants, one block per slide; what is said on a main
slide lives in the speaker script (see above).

Prefer the builder. On a machine without Node (the presenting laptop) edit the .pptx directly in PowerPoint and repeat the change in the builder before any later rebuild.

**The month of the review.** It appears in one place only: the last line of Slide 1
("... · Final review, November 2026"), which is one text box. To change it by hand, open Slide 1 in
PowerPoint, click that line and type the new month. In the builder it is the constant `REVIEW_DATE`.
The footers of the other slides read "RegContest · Final review" and carry no date, and the timeline on
Slide 19 says "Final review" without a month, so nothing else needs changing.

## Demo screenshots (backup slides)

If `../demo/backup/screenshots/step-NN-<id>.png` files exist, the builder adds twelve backup slides, one
story step per slide (Slides 25 to 36), and puts step 6 on the demonstration slide (Slide 15). Each backup
slide shows the whole 16:9 screenshot about 9.4 inches wide, with the actor, the step number and the cue
line in a column beside it. A step whose screenshot is missing is skipped with a warning, and the slides
after it move up by one; if the folder is empty no backup slide is emitted and the builder says so.
Rebuild after new screenshots are taken; nothing else needs changing.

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
