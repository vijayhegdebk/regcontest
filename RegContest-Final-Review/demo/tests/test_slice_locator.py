"""Tests for the launcher's search for the reference implementation.

Standard library only (no httpx, no FastAPI), so they run on any machine:

    python -m pytest RegContest-Final-Review/demo/tests/test_slice_locator.py -q
"""

from __future__ import annotations

import sys
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parents[1] / "server"
sys.path.insert(0, str(SERVER_DIR))

import slice_locator  # noqa: E402


def _make_slice(root: Path) -> Path:
    slice_dir = root / slice_locator.SLICE_NAME
    (slice_dir / "regcontest").mkdir(parents=True)
    (slice_dir / "regcontest" / "service.py").write_text("# stand-in\n", encoding="utf-8")
    return slice_dir


def test_normal_repository_layout(tmp_path, monkeypatch):
    monkeypatch.delenv("REGCONTEST_SLICE", raising=False)
    slice_dir = _make_slice(tmp_path / "repo")
    demo = tmp_path / "repo" / "RegContest-Final-Review" / "demo"
    demo.mkdir(parents=True)
    found, tried = slice_locator.find_slice(demo)
    assert found == slice_dir.resolve()
    assert tried[0].name == slice_locator.SLICE_NAME


def test_zip_unpacked_one_folder_too_deep(tmp_path, monkeypatch):
    # <repo>/RegContest-Final-Review/RegContest-Final-Review/demo
    monkeypatch.delenv("REGCONTEST_SLICE", raising=False)
    slice_dir = _make_slice(tmp_path / "files" / "regcontest-repo")
    demo = (tmp_path / "files" / "regcontest-repo" / "RegContest-Final-Review"
            / "RegContest-Final-Review" / "demo")
    demo.mkdir(parents=True)
    found, _ = slice_locator.find_slice(demo)
    assert found == slice_dir.resolve()


def test_outside_the_repository_reports_what_to_do(tmp_path, monkeypatch):
    monkeypatch.delenv("REGCONTEST_SLICE", raising=False)
    demo = tmp_path / "Downloads" / "RegContest-Final-Review" / "demo"
    demo.mkdir(parents=True)
    found, tried = slice_locator.find_slice(demo)
    if found is not None:  # a real checkout above the temporary folder; nothing to assert
        return
    message = slice_locator.not_found_message(demo, tried)
    assert "git checkout final-review-deck-and-demo" in message
    assert "RegContest_Final_Demo_Offline.html" in message
    assert message.isascii()


def test_environment_variable_overrides_the_search(tmp_path, monkeypatch):
    slice_dir = _make_slice(tmp_path / "elsewhere")
    demo = tmp_path / "Downloads" / "RegContest-Final-Review" / "demo"
    demo.mkdir(parents=True)
    monkeypatch.setenv("REGCONTEST_SLICE", str(slice_dir))
    found, _ = slice_locator.find_slice(demo)
    assert found == slice_dir.resolve()


def test_a_folder_without_the_code_is_not_accepted(tmp_path, monkeypatch):
    monkeypatch.delenv("REGCONTEST_SLICE", raising=False)
    (tmp_path / "repo" / slice_locator.SLICE_NAME).mkdir(parents=True)  # empty: no service.py
    assert slice_locator.is_slice(tmp_path / "repo" / slice_locator.SLICE_NAME) is False


def test_virtual_environment_python_is_found(tmp_path):
    slice_dir = _make_slice(tmp_path / "repo")
    assert slice_locator.venv_python(slice_dir) is None
    scripts = slice_dir / ".venv" / "Scripts"
    scripts.mkdir(parents=True)
    (scripts / "python.exe").write_text("", encoding="utf-8")
    assert slice_locator.venv_python(slice_dir) == scripts / "python.exe"
