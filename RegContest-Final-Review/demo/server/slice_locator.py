"""Find the reference implementation (``regcontest-vertical-slice``) from the demo folder.

The demo runs the project's own code, so it has to know where that code is. The
normal layout is the repository itself::

    <repo>/regcontest-vertical-slice/
    <repo>/RegContest-Final-Review/demo/      <- this demo

A zip file unpacked with "Extract All" often lands one folder too deep
(``RegContest-Final-Review/RegContest-Final-Review/demo``). To survive that, the
folder is searched for beside EVERY folder above the demo, nearest first. The
environment variable ``REGCONTEST_SLICE`` overrides the search.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List, Optional, Tuple

SLICE_NAME = "regcontest-vertical-slice"
_MARKER = Path("regcontest") / "service.py"


def is_slice(path: Path) -> bool:
    try:
        return (path / _MARKER).is_file()
    except OSError:
        return False


def find_slice(start: Path) -> Tuple[Optional[Path], List[Path]]:
    """Return ``(slice_dir or None, the places that were tried)``.

    ``start`` is the demo folder. Nothing is read or changed; only the presence of
    ``regcontest/service.py`` is tested.
    """
    tried: List[Path] = []
    override = os.environ.get("REGCONTEST_SLICE")
    if override:
        candidate = Path(override).expanduser()
        tried.append(candidate)
        if is_slice(candidate):
            return candidate.resolve(), tried
    for parent in Path(start).resolve().parents:
        candidate = parent / SLICE_NAME
        tried.append(candidate)
        if is_slice(candidate):
            return candidate, tried
    return None, tried


def venv_python(slice_dir: Path) -> Optional[Path]:
    """The Python of the reference implementation's own virtual environment, if any."""
    for rel in (Path(".venv") / "Scripts" / "python.exe", Path(".venv") / "bin" / "python"):
        candidate = Path(slice_dir) / rel
        if candidate.exists():
            return candidate
    return None


def not_found_message(demo_dir: Path, tried: List[Path]) -> str:
    """Plain ASCII, for a Windows console: what is wrong and exactly how to fix it."""
    demo_dir = Path(demo_dir)
    lines = [
        "Cannot find the reference implementation (the folder %s)." % SLICE_NAME,
        "It was looked for beside every folder above this demo, starting with:",
    ]
    lines += ["  %s" % p for p in tried[:3]]
    lines += [
        "",
        "This demo runs the project's own code, so the folder RegContest-Final-Review",
        "has to be inside your copy of the regcontest repository, directly beside",
        "%s:" % SLICE_NAME,
        "    <repository>/%s/" % SLICE_NAME,
        "    <repository>/RegContest-Final-Review/demo/start_demo.bat",
        "",
        "If you unpacked a zip file, it went outside the repository. Either move the",
        "folder RegContest-Final-Review into the repository, or take it from git there:",
        "    git fetch origin final-review-deck-and-demo",
        "    git checkout final-review-deck-and-demo",
        "",
        "Until then you can still present from the recorded run (no server needed):",
        "    %s" % (demo_dir / "offline" / "RegContest_Final_Demo_Offline.html"),
    ]
    return "\n".join(lines)
