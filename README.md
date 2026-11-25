# RegContest

**Contestability-by-Construction for Agentic Banking Decisions**

A runtime framework where every AI-driven banking decision is generated together with a self-contained, machine-verifiable *contestability artifact* — enabling customer-side recourse in bounded time without re-invoking the original model.

---

## What this project is

When a bank's AI rejects a personal loan application in 8 seconds, today's customer takes 14 days to push back through a manual grievance process. The asymmetry is widening as banks adopt agentic AI: there is no longer a single model to inspect, and existing bank-side governance frameworks (Wells Fargo's Sudjianto et al. 2026, Barclays' MI9, Policy Cards, GaaS) provide strong runtime governance for the bank but no structured handle for the customer.

RegContest closes that gap. Each AI banking decision ships with an artifact containing:

1. **Minimal counterfactual flip conditions** — the smallest input changes that would have produced a different outcome.
2. **Bound policy clauses** — the specific rules that constrained the decision, traceable to regulation.
3. **Pre-computed appeal path** — exactly what evidence would overturn the decision, with an SLA per option.
4. **Causal derivation tree** — a reconstructible chain from inputs through policy through model contribution to the final decision.

Re-decisioning, when the customer submits evidence, is processed deterministically against the artifact — *without re-invoking the original model*. The soundness theorem on this re-decisioning is the formal contribution of the work.

## Where this project sits

| Dimension | RegContest |
|---|---|
| **Domain** | Regulated banking (India primary, EU/US generalisation) |
| **Anchor regulation** | RBI Digital Lending Guidelines, Section 6 (grievance redressal) |
| **Closest prior work** | Sudjianto et al. 2026 (bank-side runtime governance, Wells Fargo + Alan Turing) |
| **What's new** | The customer-facing artifact and its soundness guarantee on re-decisioning |
| **Target venue** | Workshop track at FAccT, AIES, or ICAIF |
| **Scope (M.Tech, 6 mo)** | One use case (Personal Loan) end-to-end; second mock manifest to prove the platform abstraction |

## How this repository is organised

```
.
├── README.md                          # You are here.
├── regcontest-vertical-slice/         # THE reference implementation (Phase-1 + Phase-2, runnable)
├── RegContest-Phase1/                 # Phase-1 deliverables: report, journal draft, review packages, ESA prep
├── RegContest-Phase2/                 # Phase-2 docs: PHASE2.md traceability (ESA item → code → evidence), E7 protocol
├── RegContest-Final-Review/           # Final review (Nov 2026): whole-project deck, speaker script + Q&A, story demo
├── data/                              # Dataset work: synthetic generator, Kaggle backbone, fidelity validation
├── docs/                              # Long-form documentation rendered in the UI
├── design/
│   ├── architecture/                  # System architecture (HTML and draw.io)
│   ├── schemas/                       # Contestability artifact schema (versioned)
│   └── regulatory/                    # RBI §6 mapping and other regulation work
├── paper/
│   ├── references/                    # BibTeX, key papers, related-work table
│   └── figures/                       # Figures destined for the paper
├── planning/                          # Project brief, 24-week plan, premortem, Phase-1 submission plan
├── presentations/                     # Decks: zeroth/first/second/third reviews + ESA
├── code/                              # Full-platform layout (design target; see regcontest-vertical-slice/)
├── webapp/                            # Project portal: docs + results, and the end-to-end Demo (user journey)
├── legacy/ui/                         # SUPERSEDED — the original workspace UI, replaced by webapp/
├── guidelines/                        # PES/GL programme guidelines and samples
├── scripts/                           # Deck/report build scripts
└── .github/                           # CI, issue templates
```

Each top-level directory has its own README explaining what lives there and how to extend it.

## Quick links

- **Project brief**: [`planning/project_brief.md`](planning/project_brief.md)
- **24-week plan**: [`planning/24_week_plan.md`](planning/24_week_plan.md)
- **Premortem (top 10 failure modes)**: [`planning/premortem.md`](planning/premortem.md)
- **Related work positioning**: [`paper/references/related_work.md`](paper/references/related_work.md)
- **Architecture diagram**: [`design/architecture/RegContest_Architecture.html`](design/architecture/RegContest_Architecture.html) (open in browser) or [`design/architecture/RegContest_Architecture.drawio`](design/architecture/RegContest_Architecture.drawio) (open in diagrams.net)
- **Artifact schema**: [`design/schemas/contestability_artifact_v0_1.md`](design/schemas/contestability_artifact_v0_1.md)
- **RBI §6 mapping**: [`design/regulatory/rbi_dl_section_6_mapping.md`](design/regulatory/rbi_dl_section_6_mapping.md)
- **Reference implementation (runnable)**: [`regcontest-vertical-slice/`](regcontest-vertical-slice/) — `make demo` / `make eval` / `make test`
- **Phase-2 traceability**: [`RegContest-Phase2/PHASE2.md`](RegContest-Phase2/PHASE2.md)
- **Phase-1 deliverables index**: [`RegContest-Phase1/FINAL_DELIVERABLES.md`](RegContest-Phase1/FINAL_DELIVERABLES.md)
- **Final review package (deck, script, Q&A, live story demo)**: [`RegContest-Final-Review/`](RegContest-Final-Review/README.md) — start the demo with `RegContest-Final-Review/demo/start_demo.bat`
- **Zeroth review deck**: [`presentations/zeroth_review/RegContest_Zeroth_Review.pptx`](presentations/zeroth_review/RegContest_Zeroth_Review.pptx)
- **End-to-end user journey (demo UI)**: [`webapp/`](webapp/) — see [Demo section](webapp/README.md#demo-section-needs-the-backend-running). Needs two terminals: `make serve` in `regcontest-vertical-slice/`, then `npm run dev` in `webapp/`; open <http://localhost:5180/#/demo/journey>
- **Superseded UI**: [`legacy/ui/`](legacy/ui/) — the original workspace UI, replaced by `webapp/`

## The user journey, end to end

The demo walks one applicant at a fictional bank (*Meridian Retail Bank*) through the whole
contestability loop. Both views are driven by live calls to the vertical-slice service — no
outcome is hardcoded.

| Step | Actor | What happens |
|---|---|---|
| 1 | Customer | Applies for a personal loan. |
| 2 | Bank | Policy engine checks hard regulatory clauses (RBI FOIR cap). |
| 3 | Bank | Credit model scores the application — **once**. |
| 4 | **RegContest** | Co-emits a signed contestability artifact; refuses to emit if it would be incomplete. |
| 5 | Customer | Receives the rejection **plus** the minimal, actionable changes that would flip it. |
| 6 | Customer | Makes one change and contests. |
| 7 | **RegContest** | Re-decides from the artifact alone — approved, `model_invoked = false`, ~1 ms. Escalates instead of guessing when the bound doesn't settle it. |
| 8 | Auditor | Verifies signature, completeness and RBI §6 coverage, with per-field Merkle disclosure. |

Two ways to view the same journey:

- **Mode A — guided journey** (`#/demo/journey`): the eight steps above, narrated, with a swimlane
  strip showing which actor is active and where RegContest sits relative to the bank's stack.
- **Mode B — live console** (`#/demo/console`): the same journey as working screens — customer app,
  underwriter console, auditor view. Contest values are editable, so the fail-closed escalation
  path is reachable by hand.

## Current status (July 2026)

- ✅ Project framing and positioning locked
- ✅ Literature foundation verified (Tier 1–4 citations confirmed)
- ✅ Architecture designed (full platform + M.Tech vertical slice)
- ✅ Artifact schema specified (v0.1; extended to v0.2 in Phase-2)
- ✅ RBI Digital Lending §6 mapped end-to-end and enforced in code
- ✅ 24-week plan with phase gates; premortem (10 failure modes + mitigations)
- ✅ All Phase-1 review decks delivered (zeroth → ESA); report + journal drafts in `RegContest-Phase1/`
- ✅ **Reference implementation** in `regcontest-vertical-slice/` — end-to-end, measured
  (overhead p95 < 100 ms; inside-region soundness 100%; §6 coverage 100%)
- ✅ Dataset work in `data/` (synthetic generator, Kaggle backbone, fidelity validation)
- ✅ **Phase-2 implemented** per ESA slide 13 — see `RegContest-Phase2/PHASE2.md`:
  region enlargement (escalation 72.9% → 17.9%, zero unsound), drift detector,
  Merkle selective disclosure, multi-agent flow trace, second use case (card limit)
- ⏳ Pending (human/external): Locust 30-min load run, backup screencast, E7 user
  study, Olympus-template port of the ESA deck, workshop paper submission

## Working assumptions

- **Effort**: 25 hours/week × 24 weeks, with a 2-week buffer for unexpected delays.
- **Author**: Senior Technical Manager at Infosys Finacle, 15 years in banking systems, doing M.Tech alongside full-time work.
- **Guide**: TBD.
- **Defence date**: October 2026 (tentative).

## License

To be decided before public release. For now, all rights reserved.

## Contact

Maintainer to be added when repository is published.
