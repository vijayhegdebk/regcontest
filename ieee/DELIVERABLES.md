# RegContest — deliverables register

Every report, paper, deck and notebook in the repository, what it is for, and
whether it is the version to use. Paths are relative to the repository root.

**Two independent activities.** The graded **M.Tech submission to PES University**
and the **IEEE research track** are separate deliverable sets, built from separate
sources, on separate timelines. They are not synced and must not be:
the ESA bundles are submitted academic records, while the IEEE track continues to
be revised. A change made to one does not belong in the other.

Status legend: **FINAL** — use this one · **SUBMITTED** — a frozen academic record,
do not edit · **SUPERSEDED** — kept for history · **BUILD OUTPUT** — regenerated,
never edited by hand · **HISTORICAL** — point-in-time record of a past event.

---

## The register

| # | Deliverable | Path | For | Status |
|---|---|---|---|---|
| **IEEE research track** — `ieee/`, actively revised |
| 1 | Conference paper (source) | `ieee/paper/RegContest_Conference_Paper_IEEE.tex` | IEEE venue submission | **FINAL** |
| 2 | Conference paper (PDF) | `ieee/paper/RegContest_Conference_Paper_IEEE.pdf` | the artifact you submit | **FINAL** · 9 pp |
| 3 | Conference paper, copy | `ieee/phase2/pdf/RegContest_Conference_Paper_IEEE.pdf` | distribution copy; byte-identical to #2 | BUILD OUTPUT |
| 4 | Conference paper, earlier drafts | `ieee/paper/_superseded/` (2 drafts) | — | **SUPERSEDED** (2026-07-29) |
| 5 | Detailed research report | `ieee/phase2/pdf/RegContest_Phase2_Report_Detailed_IEEE.pdf` | full technical record: proofs, per-seed tables, appendices A–J | **FINAL** |
| 6 | ↳ builder | `ieee/phase2/report/build_report_pdf.py` + `sections.py` | XeLaTeX; auto ToC, renders Unicode | source |
| 7 | ↳ build intermediate | `ieee/phase2/report/_latex/report.pdf` | identical to #5; ignore | BUILD OUTPUT |
| 8 | Detailed report, PES layout | `ieee/phase2/report/RegContest_Phase2_Report_Detailed_IEEE.docx` | same content as #5 in university report format, for guide/mentor review | **FINAL** |
| 9 | ↳ builder | `ieee/phase2/report/build_report_pes.py` + `sections.py` | shares `sections.py` with #6 — rebuild both | source |
| 10 | Concise report (.docx) | `ieee/phase2/report/RegContest_Phase2_Report_Concise_IEEE.docx` | short circulation version | **FINAL** |
| 11 | Concise report (PDF) | `ieee/phase2/pdf/RegContest_Phase2_Report_Concise_IEEE.pdf` | export of #10 | **SUPERSEDED** — 2026-08-10, predates the current wording; needs a Word re-export |
| 12 | Review decks | `ieee/phase2/presentations/*.pptx` and `ieee/phase2/pdf/RegContest_Phase2_{First,Second,Third}_Review_IEEE.pdf` | records of IEEE-track reviews already given | HISTORICAL — not regenerated |
| 13 | Implementation notebook | `ieee/phase2/notebook/RegContest_Phase2_Implementation_IEEE.ipynb` | IEEE-track code walkthrough | current |
| 14 | Mechanised proof | `ieee/theory/BoxSoundness.lean` | Lean 4 machine-check of Thm. 1 | **FINAL** |
| 15 | Results of record | `ieee/experiments/results.json` | every number in #1–#11 traces here | **FINAL** |
| **M.Tech Phase-2 (PES)** — submitted July 2026 |
| 16 | **Phase-2 ESA bundle** | `RegContest-Phase2-ESA-Submission/` | the graded Phase-2 submission | **SUBMITTED** |
| 17 | ↳ ESA report | `…/PES2PGE24DS217_Phase2_Final_Report_PES.pdf` / `.docx` | PES format, Ch. 1–7, no appendices | **SUBMITTED** |
| 18 | ↳ ESA deck | `…/PES2PGE24DS217_Phase2_ESA_Review_PPT_PES.pptx` | 16-slide ESA presentation | **SUBMITTED** |
| 19 | ↳ implementation notebook | `…/PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb` | 100% code as executable cells + executed run, 24 tests | **SUBMITTED** |
| 20 | ↳ journal paper | `…/PES2PGE24DS217_Journal_Paper_Preview_PES.pdf` + `_Overleaf_PES.zip` | the journal-paper deliverable **for PES** — a different, shorter paper than #1 | **SUBMITTED** |
| 21 | ↳ zipped bundle | `PES2PGE24DS217_Phase2_ESA_Submission_PES.zip` | what was uploaded | **SUBMITTED** |
| 22 | Working copies of #17–#19 | `RegContest-Phase2/phase2-report/`, `phase2-notebook/` | byte-identical to the bundle | duplicate of #16 |
| 23 | Phase-2 traceability | `RegContest-Phase2/PHASE2.md`, `PHASE2_V2.md` | ESA item → code → evidence; open-items ledger | current |
| 24 | Phase-2 internal-review decks | `presentations/phase2_{first,second,third}_review/*.pptx` | the three internal reviews | HISTORICAL |
| **M.Tech Phase-1 (PES)** — submitted July 2026 |
| 25 | **Phase-1 ESA bundle** | `RegContest-Phase1-ESA-Submission/` | the graded Phase-1 submission | **SUBMITTED** |
| 26 | ↳ ESA report | `…/PES2PGE24DS217_Phase1_Final_Report_PES.pdf` / `.docx` | PES format | **SUBMITTED** |
| 27 | ↳ ESA deck | `…/PES2PGE24DS217_Phase1_ESA_Review_PPT_PES.pptx` | Phase-1 ESA presentation | **SUBMITTED** |
| 28 | ↳ notebook + journal draft | `…/PES2PGE24DS217_RegContest_Phase1_Implementation_PES.ipynb`, `…_Phase1_Journal_Paper_Draft_PES.pdf` | Phase-1 asks for a journal *draft*, not publication proof | **SUBMITTED** |
| 29 | ↳ zipped bundle | `PES2PGE24DS217_Phase1_ESA_Submission_PES.zip` | what was uploaded | **SUBMITTED** |
| 30 | Phase-1 report, early version | `RegContest-Phase1/phase1-report/_superseded/RegContest_Phase1_Report_PES_2026-06-14.docx` | 2026-06-14, 52 KB | **SUPERSEDED** by #26 |
| 31 | Phase-1 internal-review decks | `presentations/{zeroth,first,second,third}_review/*.pptx` | the four early reviews | HISTORICAL |
| 32 | ↳ earlier cuts | `…/RegContest_First_Review.pptx`, `…/RegContest_Third_Review.pptx` | replaced by `_Corrected` / `_v2` alongside them | **SUPERSEDED** |
| 33 | Phase-1 ESA deck, earlier cut | `presentations/esa/RegContest_Phase1_ESA.pptx` | replaced by `_Final.pptx` | **SUPERSEDED** |
| 34 | Claims ledger | `RegContest-Phase1/review-analysis/claims-status.md` | every claim → evidence; the honesty guardrail | current |
| 34b | ESA zips *as uploaded* | `_superseded/PES2PGE24DS217_Phase{1,2}_ESA_Submission_as-uploaded-*.zip` | the bundles under their **original filenames**, before the `_PES` rename — cite these to prove what the university actually received | **SUPERSEDED** (kept as proof of record) |
| **M.Tech-track conference paper** — the fork origin |
| 35 | Conference paper | `conference-paper/regcontest-ieee/main.tex` / `main.pdf` | the M.Tech-track paper `ieee/paper/` was **forked from** (2026-07-28) | **SUPERSEDED** for IEEE purposes by #1 |
| **Reference material** (not deliverables) |
| 36 | PES guidelines | `guidelines/PES MTech WE Project Guidelines.docx.pdf` | phase/review requirements, marks, submission rules | reference |
| 37 | PES process note | `guidelines/Brief Explanation regarding complete Individual Project Process (1)-1.docx` | reviews, guidance calls, ESA panel composition | reference |
| 38 | PES report template | `guidelines/Sample-Project-Phase-1-Report.pdf` | the structure #17/#26 and #8 follow | reference |

---

## Which one do I send?

| If you need… | Send |
|---|---|
| The IEEE paper | `ieee/paper/RegContest_Conference_Paper_IEEE.pdf` (#2) |
| The full technical record behind it | `ieee/phase2/pdf/RegContest_Phase2_Report_Detailed_IEEE.pdf` (#5) |
| The same, in university report format | `ieee/phase2/report/RegContest_Phase2_Report_Detailed_IEEE.docx` (#8) |
| Proof of what was submitted to PES for Phase 2 | `RegContest-Phase2-ESA-Submission/` (#16) |
| Proof of what was submitted to PES for Phase 1 | `RegContest-Phase1-ESA-Submission/` (#25) |
| A live demo | `webapp/` → `#/demo/journey`, backend `make serve` |

---

## Build order (IEEE track only)

`sections.py` and `results.json` feed several outputs. After changing either:

```bash
cd ieee
.venv/Scripts/python.exe phase2/report/build_report.py       # -> #10
.venv/Scripts/python.exe phase2/report/build_report_pes.py   # -> #8
.venv/Scripts/python.exe phase2/report/build_report_pdf.py   # -> #5
cd paper && pdflatex RegContest_Conference_Paper_IEEE.tex   # twice           # -> #2
cp RegContest_Conference_Paper_IEEE.pdf ../phase2/pdf/   # -> #3
```

Then, **from an interactive desktop session**, `powershell -ExecutionPolicy Bypass
-File ieee/phase2/export_pdf.ps1` for #11 and the decks. Word COM automation hangs
in a non-interactive shell, which is why #11 is currently behind.

**Editing a generator is not the same as rebuilding the artifact.** A wording fix in
`build_report*.py` or `sections.py` does not reach the `.docx`/`.pdf` until the
builder is re-run. This is what left #5 twelve days stale once already.

### Unicode glyphs in the .docx (fixed — do not regress)

Times New Roman has **no glyph** for eight operators used in the formal chapters:
`∀ ∅ ∈ ∧ ∪ ⊆ ⟨ ⟩`, so Word rendered them as empty boxes. Two causes, both handled at
the end of `build_report_pes.py`: python-docx's `font.name` writes only the
`w:ascii`/`w:hAnsi` slots (Word picks non-Latin codepoints from `w:cs`/`w:eastAsia`),
and the font genuinely lacks the glyphs. `_apply_glyph_fallback()` splits the
affected runs and renders **only those characters** in Cambria, verified against the
installed font's `cmap`; surrounding text keeps Times New Roman.

Check any new notation before shipping:

```python
from fontTools.ttLib import TTFont; import os
f = TTFont(os.path.join(os.environ["WINDIR"], "Fonts", "times.ttf"))
cmap = set().union(*[set(t.cmap) for t in f["cmap"].tables])
print([c for c in "your new symbols" if ord(c) not in cmap])   # -> add to TNR_MISSING
```

**#5 is not affected**: its builder emits real LaTeX math (`x $\in$ B`). Note that
`pdftotext` cannot map math-font glyphs back to Unicode, so extracted text shows a
gap where the symbol is — an extraction artifact, not a rendering fault. Verify PDFs
by rendering a page to an image, never by `pdftotext`.

---

## Open items, by owner

**M.Tech track** — `RegContest-Phase2/PHASE2.md`:

- #5 the 100-user/30-min Locust run has never been executed; decks must keep the
  "single-process eval" wording until it is
- #17 backup screencast — not recorded
- #18 30-minute stability run — not measured

`ieee/experiments/load_test.json` does **not** close these: it is IEEE-track
evidence, runs 40–60 s rather than 30 min, and `CLAUDE.md`'s isolation rule forbids
M.Tech claims resting on `ieee/`.

**IEEE track** — from the external reviews:

- no interval-bound-propagation baseline exists (only the four E4 arms)
- HELOC re-run retaining special codes is blocked on giving the box model explicit
  missing-value semantics first
- DiCE baseline protocol needs documenting; adversarial tests (NaN, ±inf, exact
  threshold values, malformed trees) not written
- the novelty claim is a *targeted* not systematic review; the stronger wording
  needs a recorded search protocol
- for PES Phase-2 the guidelines ask for journal paper **publication proof**; #1 is
  submission-ready but not submitted, so no proof exists yet

---

## Honesty guardrail (applies to everything above)

Per `CLAUDE.md`: never present targets or plans as results; never claim
load-testing, user-study or deployment evidence that does not exist; every reported
number must trace to a committed seeded run. Two consequences visible in these
documents: claims read **"no unsound automatic decision was observed in 309,600
tested evaluations"** rather than "zero unsound decisions", because observed absence
bounds but does not establish the rate over all inputs; and the expert-panel study is
**pre-registered and not run**, stated as such in its own heading.
