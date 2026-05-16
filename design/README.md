# `design/`

Design and specification artifacts. The things you think about and draw before you code.

## Structure

```
design/
├── architecture/                      # System architecture diagrams
│   ├── RegContest_Architecture.html   # Layered view, opens in any browser
│   └── RegContest_Architecture.drawio # Editable in diagrams.net
├── schemas/                           # Data structure specifications
│   └── contestability_artifact_v0_1.md
└── regulatory/                        # Regulation mappings
    └── rbi_dl_section_6_mapping.md
```

## How to view the architecture

The HTML version (`RegContest_Architecture.html`) is the easiest to share. Open it in any browser — no installation required, prints cleanly.

The draw.io version (`RegContest_Architecture.drawio`) is editable. Open it at <https://app.diagrams.net> using File → Open From → Device, or in the desktop drawio app.

## What goes here vs. elsewhere

- **`design/`** is where things start. Schemas, diagrams, regulation mappings.
- **`code/`** is where designs become implementations.
- **`docs/`** is where designs get explained to others.
- **`paper/`** is where designs become research claims.

A schema lives in `design/schemas/` until it has a corresponding implementation in `code/regcontest/`. After that the markdown spec stays here as the canonical reference; the code is the running representation.
