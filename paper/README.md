# `paper/`

Workshop / conference paper drafts and supporting materials.

## Structure

```
paper/
├── references/
│   ├── related_work.md     # The canonical literature positioning
│   └── notes_*.md          # One file per major reference (built up over Week 1)
└── figures/                # Figures destined for the paper
```

## Status

🚧 Paper drafting begins Phase 3 (weeks 13–20). For now, only the related-work table is populated.

## Target venues, in order of preference

1. **FAccT** (ACM Conference on Fairness, Accountability, and Transparency) — best venue match. Workshop track is the realistic target.
2. **AIES** (AAAI/ACM Conference on AI, Ethics, and Society) — strong second choice.
3. **ICAIF** (ACM International Conference on AI in Finance) — narrower domain match; submit if FAccT/AIES windows don't align.

## Priority claim

A short preprint (4–6 pages) goes to **arXiv at Month 4** even if the full paper isn't ready. This is the timestamp that establishes priority against parallel work.

## Sections planned

1. Introduction (problem framing, the 8-seconds-to-14-days gap)
2. Related Work (table from `references/related_work.md`)
3. The Contestability Artifact (the four components)
4. The Re-Decisioning Runtime (architecture and the soundness theorem)
5. Implementation (reference system on Indian retail credit)
6. Evaluation (latency, soundness, baseline comparison)
7. Discussion (regulatory mapping, limitations, future work)
8. Conclusion

## What goes here vs. elsewhere

- `paper/references/` — what we cite and why.
- `design/schemas/` — the technical specification of the artifact (cited *from* the paper).
- `planning/` — project management material (not cited).
- `code/` — the reference implementation (cited as the OSS release).
