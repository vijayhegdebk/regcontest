"""Snapshot the current experiment outputs to a durable local archive.

Why this exists: `eval_ieee.py --out experiments/results.json` overwrites in
place, and every document in the repo reads its figures from that one file.
Before this script there was no way to answer "which run produced the numbers in
the PDF I submitted?" once a re-run had happened -- and that question was asked,
in effect, the moment a soundness fix changed the bounds and invalidated a set of
already-built documents.

Each snapshot records the source commit, whether the tree was dirty, the Python
and key package versions, and a SHA-256 for every file, so a snapshot can be tied
to a built artifact after the fact.

Usage
-----
    python ieee/artifact/archive_run.py "why-this-run-happened"
    python ieee/artifact/archive_run.py --list
    python ieee/artifact/archive_run.py --restore 2026-08-26_pre-float32-fix

Restoring copies a snapshot back over experiments/, which is how you rebuild a
document exactly as it was.
"""

import argparse
import datetime
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IEEE = os.path.dirname(HERE)
EXP = os.path.join(IEEE, "experiments")
ARCHIVE = os.path.join(EXP, "_archive")


def _sh(*a):
    try:
        return subprocess.run(a, capture_output=True, text=True,
                              cwd=IEEE).stdout.strip()
    except Exception:
        return ""


def _versions():
    out = {"python": sys.version.split()[0],
           "platform": f"{platform.system()} {platform.release()}"}
    for mod in ("numpy", "scipy", "xgboost", "lightgbm", "sklearn"):
        try:
            out[mod] = __import__(mod).__version__
        except Exception:
            out[mod] = None
    return out


def _digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(reason, label=None):
    if not os.path.isdir(EXP):
        raise SystemExit(f"no experiments dir at {EXP}")
    stamp = label or datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    stamp = re.sub(r"[^A-Za-z0-9_.-]", "-", stamp)
    dest = os.path.join(ARCHIVE, stamp)
    if os.path.exists(dest):
        raise SystemExit(f"snapshot already exists: {dest}")
    os.makedirs(dest)

    dirty = [l for l in _sh("git", "status", "--porcelain").splitlines() if l.strip()]
    man = {
        "archived_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "reason": reason,
        "commit": _sh("git", "rev-parse", "HEAD"),
        "branch": _sh("git", "rev-parse", "--abbrev-ref", "HEAD"),
        "tree_dirty": bool(dirty),
        "dirty_path_count": len(dirty),
        "environment": _versions(),
        "files": [],
    }
    for f in sorted(os.listdir(EXP)):
        p = os.path.join(EXP, f)
        if not os.path.isfile(p):
            continue
        shutil.copy2(p, os.path.join(dest, f))
        man["files"].append({"file": f, "bytes": os.path.getsize(p),
                             "sha256": _digest(p)})

    # headline figures, so a snapshot is readable without loading results.json
    rp = os.path.join(EXP, "results.json")
    if os.path.exists(rp):
        try:
            R = json.load(open(rp))
            man["grand_totals"] = R.get("grand_totals")
            man["datasets"] = sorted(R.get("datasets", {}))
        except Exception:
            pass

    json.dump(man, open(os.path.join(dest, "ARCHIVE_MANIFEST.json"), "w"), indent=2)
    print(f"snapshot -> {dest}")
    print(f"  {len(man['files'])} files | commit {man['commit'][:8]}"
          f"{' (DIRTY)' if man['tree_dirty'] else ''}")
    if man.get("grand_totals"):
        print(f"  grand_totals: {man['grand_totals']}")
    return dest


def list_snapshots():
    if not os.path.isdir(ARCHIVE):
        print("no snapshots yet")
        return
    for d in sorted(os.listdir(ARCHIVE)):
        mp = os.path.join(ARCHIVE, d, "ARCHIVE_MANIFEST.json")
        if not os.path.exists(mp):
            print(f"{d}  (no manifest)")
            continue
        m = json.load(open(mp))
        gt = m.get("grand_totals") or {}
        print(f"{d}")
        print(f"   {m['archived_at']}  commit {str(m.get('commit',''))[:8]}"
              f"{' DIRTY' if m.get('tree_dirty') else ''}"
              f"  files={len(m.get('files', []))}")
        if gt:
            print(f"   grand_totals: {gt}")
        print(f"   {m.get('reason','')[:150]}")


def restore(stamp):
    src = os.path.join(ARCHIVE, stamp)
    if not os.path.isdir(src):
        raise SystemExit(f"no snapshot {stamp}")
    # never silently destroy the live run
    snapshot(f"auto-snapshot taken before restoring {stamp}")
    n = 0
    for f in sorted(os.listdir(src)):
        if f == "ARCHIVE_MANIFEST.json":
            continue
        shutil.copy2(os.path.join(src, f), os.path.join(EXP, f))
        n += 1
    print(f"restored {n} files from {stamp} into experiments/")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reason", nargs="?", help="why this run was archived")
    ap.add_argument("--label", help="snapshot directory name (default: timestamp)")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--restore", metavar="STAMP")
    a = ap.parse_args()
    if a.list:
        list_snapshots()
    elif a.restore:
        restore(a.restore)
    elif a.reason:
        snapshot(a.reason, a.label)
    else:
        ap.print_help()
