# Contributing

This repository is currently maintained by a single author for an M.Tech project.

External contributions are not solicited until the OSS release (Phase 3 of the build plan). After that, this document will be expanded.

## For the author's reference

### Commit style

Keep commit messages descriptive. Suggested format:

```
<area>: <short description>

Longer body if needed, explaining the why. Reference issues
if any.
```

Areas include: `planning`, `design`, `paper`, `code`, `ui`, `docs`, `presentations`.

Example:
```
design: lock artifact schema v0.1

Per the 24-week plan, the schema is locked at end of Week 4.
Changes after this point go into a separate v0.2 schema, leaving
v0.1 stable for the rest of the M.Tech implementation.
```

### Branching

For the M.Tech phase: work directly on `main`. Branching is unnecessary overhead for a solo author.

After OSS release: standard fork + PR workflow.

### What lives in commits vs. issues

- **Commits** carry the actual changes and their rationale.
- **GitHub Issues** are for tracking outstanding work and decisions. Use them especially for:
  - Phase gate decisions (mark them with `gate` label).
  - Schema change proposals (label `schema-change`).
  - Premortem-triggered concerns (label `risk`).

### File-naming conventions

- Markdown files: lowercase with underscores. `project_brief.md`, not `Project Brief.md`.
- Schemas and specifications: version in the filename. `contestability_artifact_v0_1.md`.
- Slide decks: `RegContest_<ReviewName>.pptx` (PascalCase OK here because filename appears in handouts).
