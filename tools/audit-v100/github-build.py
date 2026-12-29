#!/usr/bin/env python3
"""Build the exact V100 Site projection from the richer portable GitHub archive.

The original pack.py and test-pack.py run untouched against a temporary, verified
authoring view. Historical source remains in dist; no file is removed or renamed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
LAYOUT = ROOT / "docs/audit-v100/github-source-layout.json"
LAYOUT_SHA = "067837e06a7c72016a7db043f1a57a4ea2a501c6cdb438085cfadfb82d6bc3d9"
BASE = ROOT / "docs/audit-v99/static-manifest.json"
BASE_SHA = "63fc3a885512603f890d28e08a5fd32de9fc8de40dfb431709dafcfc02e32861"

def require(ok, why):
    if not ok:
        raise ValueError(why)

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def read_pinned(p, sha):
    require(not p.is_symlink() and digest(p) == sha, "changed input ledger: " + str(p))
    return json.loads(p.read_text())

def check_paths(paths, expected):
    missing, extra = sorted(expected - paths), sorted(paths - expected)
    require(not missing and not extra,
            f"unrecognized GitHub source layout; missing={missing}; extra={extra}. "
            "Assemble the source atlas and review new paths explicitly.")

def check_history(src, rows):
    for r in rows:
        p = src / r["path"]
        require(p.is_file() and not p.is_symlink() and
                p.stat().st_size == r["bytes"] and digest(p) == r["sha256"],
                "changed historical or source-only input: " + r["path"])

def place(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("destination", type=Path)
    ap.add_argument("--self-test", action="store_true",
                    help="also run the sealed fail-closed tests and history guards")
    ap.add_argument("--verify", action="store_true", help="verify existing output")
    args = ap.parse_args()
    dest = args.destination.resolve()
    src = ROOT / "dist"
    require(dest != ROOT and dest != src and src not in dest.parents,
            "output cannot be the checkout or its source tree")
    layout = read_pinned(LAYOUT, LAYOUT_SHA)
    base = read_pinned(BASE, BASE_SHA)
    old = {r["path"] for r in base["entries"]}
    historical = {r["path"] for r in layout["historicalGitHubOnly"]}
    aliases = {r["path"] for r in layout["siteSourceOnly"]}
    require(len(old) == 426 and len(historical) == 112 and len(aliases) == 6 and
            old.isdisjoint(historical | aliases) and historical.isdisjoint(aliases),
            "wrong or overlapping source namespaces")
    items = list(src.rglob("*"))
    require(not src.is_symlink() and not any(p.is_symlink() for p in items),
            "symlink in portable source")
    expected = old | aliases | historical
    paths = {p.relative_to(src).as_posix() for p in items if p.is_file()}
    check_paths(paths, expected)
    check_history(src, layout["historicalGitHubOnly"] + layout["siteSourceOnly"])

    if args.self_test:
        example = layout["historicalGitHubOnly"][0]
        cases = [
            ("extra-file", lambda: check_paths(paths | {"unreviewed.js"}, expected)),
            ("missing-history", lambda: check_paths(paths - {example["path"]}, expected)),
            ("changed-history", lambda: check_history(src, [{**example, "sha256":"00" * 32}])),
        ]
        for name, guard in cases:
            try:
                guard()
            except ValueError:
                continue
            raise AssertionError(f"portable negative control passed unexpectedly: {name}")
        print("PASS 3 portable fail-closed controls", flush=True)

    # The original packer resolves its own root from __file__; create an isolated
    # fixture with hardlinks where possible and full copies otherwise. The CI's
    # atlas restoration runs before this command; no network is needed here.
    with tempfile.TemporaryDirectory(prefix=".rally-world-v100-", dir=ROOT) as temp:
        view = Path(temp)
        for rel in sorted(old | aliases):
            place(src / rel, view / "dist" / rel)
        support = [
            "docs/audit-v99/static-manifest.json",
            "docs/audit-v100/omission-ledger.json", "docs/audit-v100/runtime-paths.json",
            "docs/audit-v100/static-manifest.json", "tools/audit-v100/pack.py",
            "tools/audit-v100/test-pack.py", "tools/audit-v100/runtime-dependencies.cjs",
        ]
        for rel in support:
            place(ROOT / rel, view / rel)
        scripts = view / "tools/audit-v100"
        if args.self_test:
            subprocess.run([sys.executable, str(scripts/"test-pack.py")], cwd=view, check=True)
        cmd = [sys.executable, str(scripts/"pack.py"), str(dest)]
        if args.verify:
            cmd.append("--verify")
        subprocess.run(cmd, cwd=view, check=True)
    print("PASS verified 112 extra GitHub history files (not uploaded); original source untouched.")

if __name__ == "__main__":
    main()
