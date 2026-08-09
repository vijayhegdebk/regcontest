# PPT Format-Compliance Audit — First / Second / Third Reviews

**Question answered:** what does each Phase-1 internal-review submission require (content + format), and do the generated decks comply?
**Sources (only these):** `guidelines/PES MTech WE Project Guidelines.docx.pdf` [PES]; `guidelines/Brief Explanation…docx` [GL].

---

## 1. What the guidelines actually mandate

### 1.1 Format rules (what the docs say — and don't say)
- [PES]: "There shall be three internal assessments (review) and one final review… The student shall **make a presentation** on the progress made before the committee." → a **presentation (PPT)** is required for each review.
- [GL]: internal reviews are **every alternate week**; a **guidance call** sits between two reviews; at each review the student "**be ready with a presentation with all the expected deliverables for that internal review**."
- [GL]: a **fixed template** is mandated **only for the ESA** ("follow the ESA PPT Template shared on Olympus"). 
- **Therefore:** for internal reviews 1–3 there is **no mandated slide template, font, logo, or slide count** in the guidelines. Format compliance = (a) it is a PPT presentation, and (b) it contains **all the listed deliverables** for that review. The recurring items "Title & Abstract" and "References" must appear **each** review.

> Implication: the decks cannot be "wrong format" against a template that doesn't exist for 1–3. The only hard format test is the **deliverable checklist** below. (ESA is the one that must be ported into the Olympus template — see `esa/esa-ppt.md`.)

### 1.2 Deliverable checklist (verbatim from the [PES] Phase-1 table)
| Review | Required deliverables |
|---|---|
| **First** | Title & Abstract · Architectural Design for Proposed System · Algorithms / Techniques · Expected outcomes · References · 30% code implementation |
| **Second** | Title & Abstract · Detailed Algo Design · Contribution of the candidate · Results obtained (intermediate) · References · 80% code implementation |
| **Third** | Title & Abstract · Overall Design · Experimental Results · Performance Evaluation · Model Comparison · References · 100% code + Demo · Journal paper version (Draft) |

---

## 2. Audit — BEFORE fixes

Legend: ✓ present · ⚠ partial/implicit · ✗ missing.

### First Review (was 11 slides)
| Required | Status | Where |
|---|---|---|
| Title & **Abstract** | ⚠ Title ✓, **Abstract ✗** | title slide only |
| Architectural Design | ✓ | Operational Picture + pipelines |
| Algorithms / Techniques | ✓ | Re-decisioning algo, training/serving, tech stack |
| **Expected outcomes** | ⚠ implicit | success criteria on Evaluation slide |
| **References** | ✗ | — |
| 30% code | ⚠ "in progress" only | Current Status slide |

### Second Review (was 8 slides)
| Required | Status |
|---|---|
| Title & **Abstract** | ⚠ Abstract ✗ |
| Detailed Algo Design | ✓ |
| Contribution of candidate | ✓ |
| Results (intermediate) | ✓ |
| **References** | ✗ |
| 80% code | ⚠ status slide |

### Third Review (was 9 slides)
| Required | Status |
|---|---|
| Title & **Abstract** | ⚠ Abstract ✗ |
| Overall Design | ✓ |
| Experimental Results | ✓ |
| **Performance Evaluation** | ⚠ folded into latency results |
| Model Comparison | ✓ |
| **References** | ✗ |
| 100% code + Demo | ⚠ demo ✓, code status implicit |
| **Journal paper (Draft)** | ✗ |

**Common gaps:** no dedicated **Abstract** slide and no **References** slide in any deck; First missing explicit **Expected Outcomes** + **code** slide; Third missing **Performance Evaluation**, **Journal draft**, explicit **code/demo** slide.

---

## 3. Fixes applied (decks rebuilt)

Added via `scripts/deck_style.js` helpers (`abstractSlide`, `referencesSlide`) and new slides in each builder:

| Deck | Slides before → after | Added |
|---|---|---|
| First Review | 11 → **15** | Abstract · Expected Outcomes · Implementation (30% vertical slice) · References |
| Second Review | 8 → **10** | Abstract · References |
| Third Review | 9 → **13** | Abstract · Performance Evaluation · Implementation (100%) + Journal Draft · References |

---

## 4. Audit — AFTER fixes (compliance)

### First Review — ✅ all deliverables present
Title & Abstract ✓ (slides 1–2) · Architectural Design ✓ · Algorithms/Techniques ✓ · Expected Outcomes ✓ (new) · References ✓ (new) · 30% code ✓ (new Implementation slide, backed by the runnable `regcontest-vertical-slice/`).

### Second Review — ✅ all deliverables present
Title & Abstract ✓ · Detailed Algo Design ✓ · Contribution ✓ · Intermediate Results ✓ · References ✓ (new) · 80% code → Status slide (honest works/in-progress/planned).

### Third Review — ✅ all deliverables present
Title & Abstract ✓ · Overall Design ✓ · Experimental Results ✓ · Performance Evaluation ✓ (new) · Model Comparison ✓ · References ✓ (new) · 100% code + Demo ✓ (new) · Journal Draft ✓ (new).

---

## 5. Honest caveats (do not overclaim in the room)
- **Code percentages (30/80/100%)** are *rubric milestones*. Today the runnable artifact is the **vertical slice** (`regcontest-vertical-slice/`), which is a credible **First-Review 30%** (decision → signed artifact → sound re-decision; 9/9 tests; monotone XGBoost AUC 0.9956). **80% and 100%** require completing the full build (DiCE, OPA/Rego, Postgres/WORM, full evaluation). The Second/Third decks present these honestly as status, not as done.
- **Result cells** in the Second/Third decks are `‹measure›` placeholders until the evaluation is run — never present them as measured.
- **ESA deck** is the only one that must be transferred into the **Olympus template** (R2-2); the internal-review decks have no mandated template.

## 6. Verdict
After the fixes, **all three internal-review decks contain every deliverable the [PES] Phase-1 table requires, in presentation form** — i.e., they comply with the only format requirement the guidelines impose on reviews 1–3. The remaining open item is execution (raising the vertical slice to the 80%/100% build), not format.
