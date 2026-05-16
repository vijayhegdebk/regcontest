# `scripts/`

One-off build and generation scripts that don't belong to any specific subproject.

## Status

Empty for now. Likely future contents:

- `generate_synthetic_dataset.py` — produces the Indian retail credit dataset used by the reference implementation.
- `regenerate_deck.sh` — rebuilds the zeroth-review deck from `build_deck.js` (deck generator is currently committed in this scripts folder if you want to regenerate).
- `compute_latency_baseline.py` — Phase 3 evaluation script.

## Why a separate scripts folder

Tools and one-off generators don't need to be importable as part of the main library, but they do need to be version-controlled because they're how key artifacts (deck, dataset, figures) get rebuilt.
