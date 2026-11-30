#!/usr/bin/env sh
# Start the RegContest final-review story demo (Linux / macOS).
# Uses the Python of regcontest-vertical-slice/.venv when it exists, else python3.
#   ./start_demo.sh            start the server and open the browser
#   ./start_demo.sh --check    run the whole story once and print PASS/FAIL
HERE="$(cd "$(dirname "$0")" && pwd)"
PY="$HERE/../../regcontest-vertical-slice/.venv/bin/python"
# A zip unpacked one folder too deep: look one level further up as well.
[ -x "$PY" ] || PY="$HERE/../../../regcontest-vertical-slice/.venv/bin/python"
[ -x "$PY" ] || PY="python3"
exec "$PY" "$HERE/run_demo.py" "$@"
