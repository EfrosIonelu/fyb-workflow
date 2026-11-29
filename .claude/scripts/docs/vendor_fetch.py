#!/usr/bin/env python3
"""Download the front-end libraries of the docs site into templates/docs-site/assets/vendor/ (gitignored).

usage: docs/vendor_fetch.py            download what is missing, verify sha256 from vendor.lock.json
       docs/vendor_fetch.py --update   re-download all and write the new hashes into the lock file

The lock file (templates/docs-site/vendor.lock.json) is committed: it pins the exact URL (with version)
and the sha256 of every file. A hash mismatch stops with an error and nothing is overwritten.
"""
import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import TEMPLATES  # noqa: E402

SITE = TEMPLATES / "docs-site"
LOCK = SITE / "vendor.lock.json"
VENDOR = SITE / "assets" / "vendor"

p = argparse.ArgumentParser()
p.add_argument("--update", action="store_true")
a = p.parse_args()

lock = json.loads(LOCK.read_text())
VENDOR.mkdir(parents=True, exist_ok=True)
changed = False
for name, item in lock["files"].items():
    target = VENDOR / name
    if target.exists() and not a.update:
        ok = not item.get("sha256") or hashlib.sha256(target.read_bytes()).hexdigest() == item["sha256"]
        print(f"{'✓' if ok else '✗ hash mismatch'} {name} (present)")
        if not ok:
            sys.exit(f"Delete {target} and run again.")
        continue
    with urllib.request.urlopen(item["url"], timeout=60) as r:
        raw = r.read()
    digest = hashlib.sha256(raw).hexdigest()
    if item.get("sha256") and not a.update and digest != item["sha256"]:
        sys.exit(f"✗ {name}: sha256 {digest} != lock {item['sha256']} — not saved")
    target.write_bytes(raw)
    if item.get("sha256") != digest:
        item["sha256"], changed = digest, True
    print(f"✓ {name} {len(raw) // 1024} KB ← {item['url']}")

if changed:
    LOCK.write_text(json.dumps(lock, indent=2) + "\n")
    print(f"lock updated: {LOCK.name} (commit it)")
