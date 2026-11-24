#!/usr/bin/env bash
# One-command reproduction of every number in the IEEE paper and the Phase-2
# report.
#
# Works from two layouts, because it is run from both:
#   * the repository        -> ieee/artifact/reproduce.sh, with slice at ../slice
#   * the container image   -> /work/reproduce.sh,        with slice at ./slice
# The previous version hard-coded the repository layout and silently resolved to
# /slice inside the container, so the "one-command reproduction" could not have
# run there. Locate the slice explicitly instead of assuming.
#
# Usage: bash reproduce.sh [PYTHON]   (defaults to `python`)
set -euo pipefail
PY="${1:-python}"
HERE="$(cd "$(dirname "$0")" && pwd)"

if   [ -d "$HERE/../slice" ]; then ROOT="$(cd "$HERE/.." && pwd)"
elif [ -d "$HERE/slice"    ]; then ROOT="$HERE"
else echo "cannot locate slice/ from $HERE" >&2; exit 1
fi
SLICE="$ROOT/slice"
DATA="$ROOT/data"
cd "$SLICE"
echo "slice: $SLICE"
echo "data : $DATA"
echo

echo "== unit tests (verifier, placement, band certificates, box bounds, cutoff-free runtime) =="
"$PY" -m pytest tests -q

echo
echo "== system-level eval on the synthetic personal-loan use case =="
"$PY" scripts/eval.py

echo
echo "== cross-dataset multi-seed evaluation (the headline battery) =="
"$PY" scripts/eval_ieee.py --seeds 10 --data-dir "$DATA"

echo
echo "== HELOC retention study: excluded vs retained population =="
"$PY" scripts/eval_ieee.py --seeds 3 --data-dir "$DATA" \
      --datasets heloc,heloc_retained \
      --out "$ROOT/experiments/heloc_retention_study.json"

echo
echo "== multi-product portfolio simulation =="
"$PY" scripts/eval_multiproduct.py

echo
echo "== HELOC dropped-population analysis =="
"$PY" scripts/analyze_heloc_drops.py

# pytest-cov is optional: the image does not always carry it, and a missing
# coverage plugin should not fail a reproduction run.
echo
if "$PY" -c "import pytest_cov" 2>/dev/null; then
  echo "== statement coverage =="
  "$PY" -m pytest tests -q --cov=regcontest --cov-report=term | tail -30
else
  echo "== statement coverage: SKIPPED (pytest-cov not installed) =="
fi

# The consistency checker lives in the report tree, which the container image
# does not copy. Skip it there rather than failing the whole run.
CHECK="$ROOT/phase2/docs/check_consistency.py"
echo
if [ -f "$CHECK" ]; then
  echo "== paper-vs-runs consistency =="
  "$PY" "$CHECK"
else
  echo "== paper-vs-runs consistency: SKIPPED (phase2/ not present in this layout) =="
fi

echo
echo "Done. Results in $ROOT/experiments/*.json"
echo "Load test is separate: start the service, then scripts/load_test.py"
