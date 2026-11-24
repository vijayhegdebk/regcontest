# RegContest — deliverables register

Every report, paper, deck and notebook in the repository, what it is for, and
whether it is the version to use. Paths are relative to the repository root.

**Two independent activities.** The graded **M.Tech submission to PES University**
and the **IEEE research track** are separate deliverable sets, built from separate
sources, on separate timelines. They are not synced and must not be:
the ESA bundles are submitted academic records, while the IEEE track continues to
be revised. A change made to one does not belong in the other.

The **Status** column is intentionally left blank — whether something has been
submitted or still needs to go is the author's call, not something this file infers
from a file date. **Built** is the last-modified date of the file on disk.

---

## The register — organised by PES deliverable

Rows follow the university's own deliverable list, phase by phase, from
`guidelines\PES MTech WE Project Guidelines.docx.pdf` (per-review expectations,
report and evaluation rules) and `guidelines\Brief Explanation regarding complete
Individual Project Process (1)-1.docx` (review cadence, ESA panel composition).

**Submission status is deliberately not recorded here.** This file states only
what exists, where it is, and when it was last built. Whether a given artifact was
submitted, accepted, or still needs to go is the author's call, not something
inferable from a file date — use the blank **Status** column to track it.

Repository root: `D:\mtech\4sem\workspace\files\regcontest-repo`

### Phase 2 — PES deliverables

| PES expects | Artifact | Full path | Built | Status |
|---|---|---|---|---|
| **Project report**, approved format, signed by guide + HoD, submitted to the Head of the Institution | Phase-2 final report (PDF) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2-ESA-Submission\PES2PGE24DS217_Phase2_Final_Report_PES.pdf` | 2026-07-16 | |
| ↳ editable source for corrections | Phase-2 final report (Word) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2-ESA-Submission\PES2PGE24DS217_Phase2_Final_Report_PES.docx` | 2026-07-16 | |
| **ESA: PPT presentation** coupled with code walkthrough / demo, before a panel of 1 GL + 1 PES member (PES mandatory) | Phase-2 ESA deck (16 slides) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2-ESA-Submission\PES2PGE24DS217_Phase2_ESA_Review_PPT_PES.pptx` | 2026-07-15 | |
| **100% code of implementation — Demo** | Phase-2 implementation notebook (all source as executable cells + executed run) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2-ESA-Submission\PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb` | 2026-07-16 | |
| ↳ live demo for the walkthrough | Demo UI (customer / underwriter / auditor screens) | `D:\mtech\4sem\workspace\files\regcontest-repo\webapp` → `#/demo/journey`, backend `D:\mtech\4sem\workspace\files\regcontest-repo\regcontest-vertical-slice` (`make serve`) | 2026-08-22 | |
| **Journal paper publication proof** | Phase-2 journal paper (PDF preview) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2-ESA-Submission\PES2PGE24DS217_Journal_Paper_Preview_PES.pdf` | 2026-07-16 | |
| ↳ Overleaf source | Phase-2 journal paper (Overleaf zip) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2-ESA-Submission\PES2PGE24DS217_Journal_Paper_Overleaf_PES.zip` | 2026-07-16 | |
| ↳ LaTeX source | Phase-2 journal paper (tex) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2-ESA-Submission\overleaf-journal-paper\main.tex` | 2026-07-16 | |
| Complete upload package | Phase-2 ESA bundle (zip) | `D:\mtech\4sem\workspace\files\regcontest-repo\PES2PGE24DS217_Phase2_ESA_Submission_PES.zip` | 2026-08-22 | |
| ↳ bundle folder | Phase-2 ESA bundle (folder + README.txt) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2-ESA-Submission` | 2026-08-22 | |
| ↳ the zip **as originally uploaded**, pre-rename | Phase-2 ESA bundle, original filenames | `D:\mtech\4sem\workspace\files\regcontest-repo\_superseded\PES2PGE24DS217_Phase2_ESA_Submission_as-uploaded-2026-07-16.zip` | 2026-07-16 | |
| **Three internal reviews** — presentation on progress before the committee | Phase-2 first review deck | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\phase2_first_review\RegContest_Phase2_First_Review.pptx` | 2026-07-19 | |
| | Phase-2 second review deck | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\phase2_second_review\RegContest_Phase2_Second_Review.pptx` | 2026-07-19 | |
| | Phase-2 third review deck | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\phase2_third_review\RegContest_Phase2_Third_Review.pptx` | 2026-07-19 | |
| ↳ ESA deck, working copy | Phase-2 ESA deck (same file as above) | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\esa2\RegContest_Phase2_ESA.pptx` | 2026-07-15 | |
| *Contribution of the candidate* · *Comparison with existing system* | Phase-2 traceability: ESA item → code → evidence | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2\PHASE2.md` | — | |
| ↳ v2 additive layer | Phase-2 v2 record (ZK proof, model card, drift, second use case) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2\PHASE2_V2.md` | — | |
| *Results obtained* · *Performance evaluation* | Runnable implementation + evaluation harness | `D:\mtech\4sem\workspace\files\regcontest-repo\regcontest-vertical-slice` (`make demo` / `make eval` / `make test`) | 2026-08-22 | |
| ↳ working copies of the report / notebook | Phase-2 report + notebook (identical to bundle) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2\phase2-report`, `…\phase2-notebook` | 2026-07-16 | |

### Phase 1 — PES deliverables

| PES expects | Artifact | Full path | Built | Status |
|---|---|---|---|---|
| **Project report**, approved format, signed | Phase-1 final report (PDF) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission\PES2PGE24DS217_Phase1_Final_Report_PES.pdf` | 2026-07-20 | |
| ↳ editable source | Phase-1 final report (Word) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission\PES2PGE24DS217_Phase1_Final_Report_PES.docx` | 2026-07-20 | |
| ↳ Overleaf source | Phase-1 report (Overleaf zip) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission\PES2PGE24DS217_Phase1_Report_Overleaf_PES.zip` | 2026-07-26 | |
| **ESA: PPT + code walkthrough / demo**, panel of 2 GL members | Phase-1 ESA deck | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission\PES2PGE24DS217_Phase1_ESA_Review_PPT_PES.pptx` | 2026-07-28 | |
| **100% code of implementation — Demo** | Phase-1 implementation notebook | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission\PES2PGE24DS217_RegContest_Phase1_Implementation_PES.ipynb` | 2026-07-16 | |
| **Journal paper version (Draft)** — Phase 1 asks for a *draft*, not publication proof | Phase-1 journal paper draft | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission\PES2PGE24DS217_Phase1_Journal_Paper_Draft_PES.pdf` | 2026-07-16 | |
| ↳ Overleaf source | Phase-1 journal paper (Overleaf zip) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission\PES2PGE24DS217_Phase1_Journal_Paper_Overleaf_PES.zip` | 2026-07-16 | |
| Complete upload package | Phase-1 ESA bundle (zip) | `D:\mtech\4sem\workspace\files\regcontest-repo\PES2PGE24DS217_Phase1_ESA_Submission_PES.zip` | 2026-08-22 | |
| ↳ bundle folder | Phase-1 ESA bundle (folder + README.txt) | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission` | 2026-08-22 | |
| ↳ nested inner copy | Phase-1 ESA inner folder + zip | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1-ESA-Submission\RegContest-Phase1-ESA` | 2026-07-28 | |
| ↳ the zip **as originally uploaded**, pre-rename | Phase-1 ESA bundle, original filenames | `D:\mtech\4sem\workspace\files\regcontest-repo\_superseded\PES2PGE24DS217_Phase1_ESA_Submission_as-uploaded-2026-07-26.zip` | 2026-07-26 | |
| **Zeroth review** — title & abstract, introduction, literature survey, proposed system, timeline, expected outcomes, references | Zeroth review deck | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\zeroth_review\RegContest_Zeroth_Review.pptx` | 2026-05-16 | |
| **First review** — architectural design, algorithms / techniques, references, 30% code | First review deck (corrected cut) | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\first_review\RegContest_First_Review_Corrected.pptx` | 2026-06-13 | |
| **Second review** — detailed algorithm design, contribution of the candidate, intermediate results, references, 80% code | Second review deck | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\second_review\RegContest_Second_Review.pptx` | 2026-06-13 | |
| **Third review** — overall design, experimental results, performance evaluation, model comparison, references, 100% code + demo, journal draft | Third review deck (v2 cut) | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\third_review\RegContest_Third_Review_v2.pptx` | 2026-06-13 | |
| ↳ ESA deck, working copy | Phase-1 ESA deck (final cut) | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\esa\RegContest_Phase1_ESA_Final.pptx` | 2026-07-16 | |
| Claims → evidence audit | Claims ledger | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1\review-analysis\claims-status.md` | — | |
| ↳ working copies of the report / notebook | Phase-1 report + notebook | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1\phase1-report`, `…\phase1-notebook` | 2026-07-20 | |

### Earlier cuts, kept for history (PES expects nothing from these)

| Artifact | Full path | Built |
|---|---|---|
| Phase-1 report, early version | `D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1\phase1-report\_superseded\RegContest_Phase1_Report_PES_2026-06-14.docx` | 2026-06-14 |
| First review deck, pre-correction | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\first_review\RegContest_First_Review.pptx` | 2026-06-13 |
| Third review deck, v1 | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\third_review\RegContest_Third_Review.pptx` | 2026-06-13 |
| Phase-1 ESA deck, earlier cut | `D:\mtech\4sem\workspace\files\regcontest-repo\presentations\esa\RegContest_Phase1_ESA.pptx` | 2026-07-04 |

---

## IEEE research track (separate activity — PES expects none of it)

Produced after and beyond the graded submission. Kept here only so the two sets are
never confused; nothing below is a PES deliverable. The conference paper is the
candidate for a future *"journal paper publication proof"* if and when it is
submitted and accepted — that decision is the author's.

| Artifact | Full path | Built |
|---|---|---|
| Conference paper (source) | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\paper\RegContest_Conference_Paper_IEEE.tex` | 2026-08-22 |
| Conference paper (PDF, 9 pp) | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\paper\RegContest_Conference_Paper_IEEE.pdf` | 2026-08-22 |
| ↳ distribution copy | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\pdf\RegContest_Conference_Paper_IEEE.pdf` | 2026-08-22 |
| ↳ earlier drafts | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\paper\_superseded` | 2026-07-29 |
| Detailed research report (PDF) | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\pdf\RegContest_Phase2_Report_Detailed_IEEE.pdf` | 2026-08-22 |
| Detailed report, PES layout (Word) | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\report\RegContest_Phase2_Report_Detailed_IEEE.docx` | 2026-08-22 |
| Concise report (Word) | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\report\RegContest_Phase2_Report_Concise_IEEE.docx` | 2026-08-22 |
| Concise report (PDF) — behind its source; needs a Word re-export | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\pdf\RegContest_Phase2_Report_Concise_IEEE.pdf` | 2026-08-10 |
| Review decks (3) | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\presentations` and `…\ieee\phase2\pdf` | 2026-07-29 |
| Implementation notebook | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\notebook\RegContest_Phase2_Implementation_IEEE.ipynb` | 2026-07-29 |
| Mechanised proof (Lean 4) | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\theory\BoxSoundness.lean` | 2026-08-22 |
| Results of record — every IEEE number traces here | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\experiments\results.json` | 2026-07-29 |
| M.Tech-track conference paper this was forked from | `D:\mtech\4sem\workspace\files\regcontest-repo\conference-paper\regcontest-ieee\main.tex` | 2026-07-28 |

---

## Reference material (rules, not deliverables)

| Document | Full path |
|---|---|
| PES M.Tech project guidelines — per-review expectations, marks, report rules | `D:\mtech\4sem\workspace\files\regcontest-repo\guidelines\PES MTech WE Project Guidelines.docx.pdf` |
| PES individual-project process — review cadence, guidance calls, ESA panels | `D:\mtech\4sem\workspace\files\regcontest-repo\guidelines\Brief Explanation regarding complete Individual Project Process (1)-1.docx` |
| PES report exemplar — the structure the reports follow | `D:\mtech\4sem\workspace\files\regcontest-repo\guidelines\Sample-Project-Phase-1-Report.pdf` |
| Sample completed project report | `D:\mtech\4sem\workspace\files\regcontest-repo\guidelines\PES2PG19CS003_ProjectReport (2).pdf` |

---

## Which one do I send?

| If you need… | Send |
|---|---|
| The IEEE paper | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\paper\RegContest_Conference_Paper_IEEE.pdf` |
| The full technical record behind it | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\pdf\RegContest_Phase2_Report_Detailed_IEEE.pdf` |
| The same, in university report format | `D:\mtech\4sem\workspace\files\regcontest-repo\ieee\phase2\report\RegContest_Phase2_Report_Detailed_IEEE.docx` |
| The PES Phase-2 package | `D:\mtech\4sem\workspace\files\regcontest-repo\PES2PGE24DS217_Phase2_ESA_Submission_PES.zip` |
| The PES Phase-1 package | `D:\mtech\4sem\workspace\files\regcontest-repo\PES2PGE24DS217_Phase1_ESA_Submission_PES.zip` |
| The packages under their original pre-rename filenames | `D:\mtech\4sem\workspace\files\regcontest-repo\_superseded\` |
| A live demo | `D:\mtech\4sem\workspace\files\regcontest-repo\webapp` → `#/demo/journey`, backend `make serve` in `…\regcontest-vertical-slice` |

---

## Run archive — which run produced which document

`eval_ieee.py` writes `experiments/results.json` **in place**, and every document
here reads its figures from that one file. So a re-run silently changes what the
next build says, and once it has happened there is no way to ask "which run
produced the numbers in the PDF I submitted?"

That question became real on 2026-08-26: a soundness fix to the box bounder
changed the bounds, which invalidated a set of already-built documents. Snapshots
exist so it can be answered next time.

```bash
# before any re-run, snapshot the current one
python ieee/artifact/archive_run.py "why this run is being replaced"

# what snapshots exist, with commit, dirty state and headline totals
python ieee/artifact/archive_run.py --list

# put a previous run back, to rebuild a document exactly as it was
python ieee/artifact/archive_run.py --restore 2026-08-26_pre-float32-fix
```

Snapshots live in `ieee/experiments/_archive/<stamp>/` and carry an
`ARCHIVE_MANIFEST.json` recording the source commit, whether the tree was dirty,
Python and package versions (numpy / scipy / xgboost / lightgbm / sklearn), a
SHA-256 per file, and the headline `grand_totals`. `--restore` snapshots the live
run first, so restoring never destroys the current one.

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

**M.Tech track** — ledger at
`D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase1\review-analysis\claims-status.md`,
carried forward in
`D:\mtech\4sem\workspace\files\regcontest-repo\RegContest-Phase2\PHASE2.md`:

- #5 the 100-user/30-min Locust run has never been executed; decks must keep the
  "single-process eval" wording until it is
- #17 backup screencast — not recorded
- #18 30-minute stability run — not measured

`D:\mtech\4sem\workspace\files\regcontest-repo\ieee\experiments\load_test.json` does
**not** close these: it is IEEE-track evidence, runs 40–60 s rather than 30 min, and
`CLAUDE.md`'s isolation rule forbids M.Tech claims resting on `ieee\`.

**IEEE track** — from the external reviews:

- no interval-bound-propagation baseline exists (only the four E4 arms)
- HELOC re-run retaining special codes is blocked on giving the box model explicit
  missing-value semantics first
- DiCE baseline protocol needs documenting; adversarial tests (NaN, ±inf, exact
  threshold values, malformed trees) not written
- the novelty claim is a *targeted* not systematic review; the stronger wording
  needs a recorded search protocol

**Cross-track note.** PES Phase-2 asks for journal paper **publication proof** —
i.e. evidence of acceptance, which is a different artifact from a paper. Both the
Phase-2 journal paper and the IEEE conference paper exist; whether either has been
submitted anywhere, and which one to put forward, is the author's call.

---

## Honesty guardrail (applies to everything above)

Per `CLAUDE.md`: never present targets or plans as results; never claim
load-testing, user-study or deployment evidence that does not exist; every reported
number must trace to a committed seeded run. Two consequences visible in these
documents: claims read **"no unsound automatic decision was observed in 309,600
tested evaluations"** rather than "zero unsound decisions", because observed absence
bounds but does not establish the rate over all inputs; and the expert-panel study is
**pre-registered and not run**, stated as such in its own heading.
