#!/usr/bin/env bash
# One-command reproduction of every number in the IEEE paper.
# Usage: bash reproduce.sh [PYTHON]   (defaults to `python`)
set -e
PY="${1:-python}"
cd "$(dirname "$0")/../slice"

echo "== unit tests (incl. verifier + placement + band certificates) =="
"$PY" -m pytest tests -q

echo "== system-level eval on the synthetic personal-loan use case (E1/E2/E3/E5) =="
"$PY" scripts/eval.py

echo "== cross-dataset multi-seed evaluation (all IEEE-track experiments) =="
"$PY" scripts/eval_ieee.py --seeds 10

echo "== multi-product portfolio run (loan 5k / card 2k / overdraft 2k) =="
"$PY" scripts/eval_multiproduct.py

echo "== HELOC dropped-population analysis =="
"$PY" scripts/analyze_heloc_drops.py

echo "== statement coverage =="
"$PY" -m pytest tests -q --cov=regcontest --cov-report=term | tail -30

echo "== paper-vs-runs consistency =="
"$PY" ../phase2/docs/check_consistency.py

echo "Done. Results in experiments/*.json (load test: start the service, then scripts/load_test.py)"
