#!/usr/bin/env python
"""Start the RegContest final-review story demo.

    python run_demo.py              start the server and open the browser
    python run_demo.py --check      run the whole story once in-process and exit
    python run_demo.py --port 8010  use another port
    python run_demo.py --no-browser do not open a browser window

One process, one port: the story UI, the demo API and the reference
implementation's own /v1 and /v2 API are all served from http://127.0.0.1:<port>/.
Use the Python environment of regcontest-vertical-slice (start_demo.bat does that
for you on Windows).
"""

from __future__ import annotations

import argparse
import importlib
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER_DIR = HERE / "server"
sys.path.insert(0, str(SERVER_DIR))

import slice_locator  # noqa: E402  (standard library only)

# Where the reference implementation is. Normally <repo>/regcontest-vertical-slice;
# found by searching upward, so a folder unpacked one level too deep still works.
SLICE, _TRIED = slice_locator.find_slice(HERE)

REQUIRED = ["fastapi", "uvicorn", "pydantic"]
OPTIONAL = {"xgboost": "the trained monotone XGBoost model (without it the analytic scorer is used)",
            "cryptography": "Ed25519 signatures (without it the HMAC fallback is used)"}

# The two self-check lines that depend on the Python environment, and the package
# whose absence makes each of them fail (see demo_server.self_check).
ENVIRONMENT_REMEDY = {"credit model is the trained monotone XGBoost": "xgboost",
                      "signatures are Ed25519": "cryptography"}


def _line(text: str = "") -> None:
    # ASCII only: Windows consoles on a legacy code page cannot print everything.
    print(text, flush=True)


def _missing(names):
    out = []
    for name in names:
        try:
            importlib.import_module(name)
        except Exception:
            out.append(name)
    return out


def _port_is_free(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        # The server (uvicorn) binds with SO_REUSEADDR on Linux and macOS, so a port
        # whose only users are connections closing down (TIME_WAIT, right after the
        # demo was stopped) is free for it; probe the same way, so that a restarted
        # demo comes back on the SAME address and an open page finds it again.
        # Not on Windows, where SO_REUSEADDR would let a port in active use look free.
        if os.name != "nt":
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((host, port))
            return True
        except OSError:
            return False


def _pick_port(host: str, wanted: int) -> int:
    for port in [wanted] + list(range(wanted + 1, wanted + 25)):
        if _port_is_free(host, port):
            return port
    raise SystemExit("No free port between %d and %d." % (wanted, wanted + 24))


def _open_when_ready(host: str, port: int, url: str) -> None:
    deadline = time.time() + 60
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                break
        except OSError:
            time.sleep(0.25)
    try:
        webbrowser.open(url)
    except Exception:
        pass


def _same_environment(slice_dir: Path) -> bool:
    try:
        return Path(sys.prefix).resolve() == (slice_dir / ".venv").resolve()
    except OSError:
        return False


def _run_in_slice_environment(slice_dir: Path):
    """Run this launcher again with the reference implementation's own Python.

    Returns the exit code, or None when nothing had to be done: there is no
    ``.venv`` in the reference implementation, or this already is that Python.
    """
    if os.environ.get("RC_DEMO_NO_RELAUNCH") == "1" or _same_environment(slice_dir):
        return None
    python = slice_locator.venv_python(slice_dir)
    if python is None:
        return None
    _line("Using the reference implementation's own Python environment:")
    _line("  %s" % python)
    _line("")
    env = dict(os.environ, RC_DEMO_NO_RELAUNCH="1")
    try:
        child = subprocess.Popen([str(python), str(Path(__file__).resolve())] + sys.argv[1:], env=env)
    except OSError as e:
        _line("Could not start it (%s); continuing with this Python." % e)
        _line("")
        return None
    while True:
        try:
            return child.wait()
        except KeyboardInterrupt:
            continue  # Ctrl+C reaches the child as well; wait for it to stop cleanly


def main() -> int:
    parser = argparse.ArgumentParser(description="RegContest final-review story demo")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser window")
    parser.add_argument("--check", action="store_true",
                        help="run the story once in-process, print PASS/FAIL, and exit")
    args = parser.parse_args()

    _line("RegContest - final review story demo")
    _line("Python %s  (%s)" % (sys.version.split()[0], sys.executable))

    if SLICE is None:
        _line("")
        _line(slice_locator.not_found_message(HERE, _TRIED))
        return 2
    _line("Reference implementation: %s" % SLICE)

    code = _run_in_slice_environment(SLICE)
    if code is not None:
        return code

    missing = _missing(REQUIRED)
    if missing:
        _line("")
        _line("Missing packages: %s" % ", ".join(missing))
        _line("Install the reference implementation's requirements into this Python:")
        _line('  "%s" -m pip install -r "%s"' % (sys.executable, SLICE / "requirements.txt"))
        return 2
    for name in _missing(list(OPTIONAL)):
        _line("Note: '%s' is not installed -> %s." % (name, OPTIONAL[name]))

    try:
        import demo_server  # noqa: E402  (imports the unmodified slice)
    except SystemExit:
        raise
    except Exception as e:
        _line("")
        _line("Could not load the demo server: %s: %s" % (type(e).__name__, e))
        _line("Check that this folder is still inside the RegContest repository and that")
        _line("the requirements of regcontest-vertical-slice are installed.")
        return 2

    _line("Model: %s   Signatures: %s" % (demo_server.MODEL_KIND, demo_server.SIGNER.scheme))

    if args.check:
        _line("")
        _line("Self-check (the whole story, in-process):")
        results = demo_server.self_check()
        for r in results:
            _line("  [%s] %s%s" % ("PASS" if r["ok"] else "FAIL", r["name"],
                                   ("  -- " + r["detail"]) if r["detail"] else ""))
        failed = [r for r in results if not r["ok"]]
        remedies = [ENVIRONMENT_REMEDY[r["name"]] for r in failed if r["name"] in ENVIRONMENT_REMEDY]
        if remedies:
            _line("")
            _line("To fix the environment, run exactly this, then run the check again:")
            for package in remedies:
                _line('  "%s" -m pip install %s' % (sys.executable, package))
        _line("")
        _line("ALL CHECKS PASSED - the demo is ready." if not failed
              else "%d CHECK(S) FAILED - fix the lines marked FAIL; if you cannot, present from "
                   "the offline replay file." % len(failed))
        return 1 if failed else 0

    port = _pick_port(args.host, args.port)
    if port != args.port:
        _line("Port %d is busy; using %d instead." % (args.port, port))
    url = "http://%s:%d/" % (args.host, port)

    _line("Warming up the model ...")
    demo_server.warm_up()

    _line("")
    _line("  Story demo :  %s" % url)
    _line("  Raw API    :  %sv1/decide   (the reference implementation, unchanged)" % url)
    _line("  Stop       :  Ctrl+C")
    _line("")

    if not args.no_browser:
        threading.Thread(target=_open_when_ready, args=(args.host, port, url), daemon=True).start()

    import uvicorn
    uvicorn.run(demo_server.app, host=args.host, port=port, log_level="warning")
    return 0


if __name__ == "__main__":
    sys.exit(main())
