#!/usr/bin/env python
"""Build the single-file offline replay of the story demo.

    python tools/build_offline.py

Reads   ui/index.html                       (the page the live server serves)
        ui/app.css, ui/js/*.js              (whatever index.html references)
        recordings/session.json             (a recording of a real run)
Writes  offline/RegContest_Final_Demo_Offline.html

The result is one self-contained HTML file: every stylesheet and script is
inlined and the recording is embedded as ``window.RC_REPLAY`` before the
application scripts, so the page starts in replay mode. It runs from file://
with no server, no Python and no network request of any kind.

Standard library only; works on Python 3.10 and later, Windows included.
The script stops with an error if index.html (or a stylesheet) references
anything it cannot inline.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

DEMO = Path(__file__).resolve().parent.parent
UI = DEMO / "ui"
INDEX = UI / "index.html"
RECORDING = DEMO / "recordings" / "session.json"
OUT = DEMO / "offline" / "RegContest_Final_Demo_Offline.html"

LINK_RE = re.compile(r"<link\b[^>]*>", re.IGNORECASE)
SCRIPT_SRC_RE = re.compile(r"<script\b([^>]*)\bsrc\s*=\s*([\"'])(.*?)\2([^>]*)>\s*</script>", re.IGNORECASE | re.DOTALL)
ATTR_RE = re.compile(r"\b(src|href|srcset|poster|data|action)\s*=\s*([\"'])(.*?)\2", re.IGNORECASE | re.DOTALL)
CSS_URL_RE = re.compile(r"url\(\s*([\"']?)(.*?)\1\s*\)", re.IGNORECASE)
CSS_IMPORT_RE = re.compile(r"@import\b", re.IGNORECASE)


class BuildError(Exception):
    pass


def _read(path: Path) -> str:
    if not path.is_file():
        raise BuildError("missing file: %s" % path)
    return path.read_text(encoding="utf-8")


def _local(ref: str) -> Path:
    """Resolve a reference from index.html (served at /, assets under /ui/) to a file."""
    clean = ref.split("#", 1)[0].split("?", 1)[0]
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", clean) or clean.startswith("//"):
        raise BuildError("index.html references a remote resource, which cannot be inlined: %s" % ref)
    target = (DEMO / clean.lstrip("/")).resolve()
    if UI.resolve() not in target.parents:
        raise BuildError("index.html references a file outside ui/: %s" % ref)
    return target


def _check_css(css: str, name: str) -> None:
    if CSS_IMPORT_RE.search(css):
        raise BuildError("%s uses @import, which cannot be inlined" % name)
    for m in CSS_URL_RE.finditer(css):
        ref = m.group(2).strip()
        if not (ref.startswith("data:") or ref.startswith("#")):
            raise BuildError("%s references an external resource: url(%s)" % (name, ref))


def _safe_script(js: str) -> str:
    # "</script" inside inline JavaScript would end the element early. "<\/script" is the
    # same string to JavaScript (in string literals, regular expressions and comments).
    js = re.sub(r"</(script)", r"<\\/\1", js, flags=re.IGNORECASE)
    return js.replace("<!--", "<\\!--")


def _safe_json(obj) -> str:
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    # Escape everything that could close the script element or start an HTML comment,
    # and the two line separators that older JavaScript engines reject in literals.
    return (text.replace("</", "<\\/").replace("<!--", "<\\u0021--")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def build() -> Path:
    html = _read(INDEX)
    try:
        recording = json.loads(_read(RECORDING))
    except ValueError as e:
        raise BuildError("recordings/session.json is not valid JSON: %s" % e)
    exchanges = recording.get("exchanges") if isinstance(recording, dict) else None
    meta = recording.get("meta") if isinstance(recording, dict) else None
    if not isinstance(exchanges, list) or not exchanges or not isinstance(meta, dict):
        raise BuildError("recordings/session.json has no meta or no exchanges; record a run first "
                         "(node tools/record_session.js)")
    if meta.get("complete") is False:
        raise BuildError("recordings/session.json is marked incomplete; record the run again")

    inlined = []

    # Stylesheets.
    def repl_link(m):
        tag = m.group(0)
        attrs = dict((k.lower(), v) for k, _q, v in ATTR_RE.findall(tag))
        rel = re.search(r"\brel\s*=\s*([\"'])(.*?)\1", tag, re.IGNORECASE)
        if not rel or rel.group(2).lower() != "stylesheet" or "href" not in attrs:
            raise BuildError("index.html has a <link> that cannot be inlined: %s" % tag)
        path = _local(attrs["href"])
        css = _read(path)
        _check_css(css, path.name)
        inlined.append(path)
        return "<style>\n/* inlined from %s */\n%s\n</style>" % (attrs["href"], css.replace("</style", "<\\/style"))

    html = LINK_RE.sub(repl_link, html)

    # Scripts; the recording goes in front of the first one.
    state = {"first": True}

    def repl_script(m):
        if "module" in (m.group(1) + m.group(4)).lower():
            raise BuildError("index.html uses a module script, which cannot be inlined: %s" % m.group(3))
        path = _local(m.group(3))
        js = _read(path)
        inlined.append(path)
        out = ""
        if state["first"]:
            state["first"] = False
            out = ("<script>\n/* A recording of a real run of the live demo; replay mode serves these responses back. */\n"
                   "window.RC_REPLAY = %s;\n</script>\n" % _safe_json(recording))
        return out + "<script>\n/* inlined from %s */\n%s\n</script>" % (m.group(3), _safe_script(js))

    html = SCRIPT_SRC_RE.sub(repl_script, html)
    if state["first"]:
        raise BuildError("index.html references no script; nothing to build")

    # Nothing may be left that the browser would have to fetch.
    probe = re.sub(r"<script>.*?</script>|<style>.*?</style>", "", html, flags=re.IGNORECASE | re.DOTALL)
    left = [m.group(0) for m in ATTR_RE.finditer(probe)
            if not m.group(3).startswith(("data:", "#")) and m.group(3).strip() != ""]
    left += re.findall(r"<(?:link|iframe|object|embed)\b[^>]*>", probe, flags=re.IGNORECASE)
    if left:
        raise BuildError("index.html still references something that was not inlined: %s" % ", ".join(left[:5]))
    for m in re.finditer(r"<style>(.*?)</style>", html, flags=re.IGNORECASE | re.DOTALL):
        _check_css(m.group(1), "an inline <style> block")

    banner = ("<!-- RegContest final-review story demo: OFFLINE REPLAY (generated file, do not edit).\n"
              "     Built by tools/build_offline.py from ui/ and recordings/session.json.\n"
              "     Recording of a real run: %s, commit %s, %d exchanges.\n"
              "     Opens from file:// and makes no request of any kind. -->\n"
              % (meta.get("recorded_at"), meta.get("commit"), len(exchanges)))
    html = re.sub(r"(<!doctype html>\s*)", lambda m: m.group(1) + banner, html, count=1, flags=re.IGNORECASE)
    if banner not in html:
        html = banner + html
    html = html.replace("\r\n", "\n")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("Wrote %s" % OUT)
    print("  %d files inlined, %d recorded exchanges, %.0f KiB" % (len(inlined), len(exchanges), OUT.stat().st_size / 1024.0))
    print("  recording: %s, commit %s" % (meta.get("recorded_at"), meta.get("commit")))
    return OUT


def main() -> int:
    try:
        build()
    except BuildError as e:
        print("BUILD FAILED: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
