# Mechanized proofs

`BoxSoundness.lean` — Theorem 1 (box soundness), machine-checked.

    lean BoxSoundness.lean      # exit 0, no errors, ~16 s

Toolchain: Lean 4.32.2, **core only** (no Mathlib), so a stock `elan` install
suffices — no 5 GB dependency build.

## What is proved

| Lean name | Statement |
|---|---|
| `tree_bounds_sound` | the pruning recursion bounds a single axis-aligned tree on every point of a box |
| `forest_bounds_sound` | summing per-tree bounds bounds the **ensemble** margin on the box (Theorem 1) |
| `forest_band_sound` | if the ensemble interval sits inside a band, every point of the box gets that band — the property `redecision.py` relies on |

## Scope (stated in the paper, not hidden)

* Formalised over `Int`, not `ℝ`. The argument is purely order-theoretic and
  transfers verbatim to any linearly ordered additive group; we prove the
  integer instance so the development stays Mathlib-free and checkable in
  seconds.
* Only Theorem 1 is mechanised. The leakage theorems (2, 3) and placement
  results (4, 5) remain paper proofs.
* The Lean development models the algorithm; it does not verify the Python
  implementation. Agreement between the two is tested, not proved
  (`tests/test_ieee.py::test_box_bounds_sound_and_tight_at_points`).
