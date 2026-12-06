#!/usr/bin/env python3
"""Build the changelog site from project/changelog/{frontend,api,concept}/*.json.

usage: docs/build.py                  -> .claude/project/docs/index.html (open it from disk)
       docs/build.py --out docs/changelog   copy the built site into the project (only when asked)
       docs/build.py --check          validate the entries only, build nothing

Every entry is validated: kind matches its folder, required fields, known block types and their required
fields, file name YYYY-MM-DD_<key>[_vN].json with the same date as "date". Errors are listed with file and block index; nothing is written when there is an error.
"""
import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import ROOT, get  # noqa: E402
from common.names import parse  # noqa: E402

SITE = ROOT / "templates" / "docs-site"
CATALOG = ROOT / "templates" / "changelog" / "all-blocks.json"
CHANGELOG = ROOT / "project" / "changelog"
KINDS = ("frontend", "api", "concept")
BLOCKS = {  # type -> required fields
    "text": ["text"], "list": ["items"], "table": ["columns", "rows"], "callout": ["text"],
    "steps": ["items"], "code": ["code"], "json": ["data"], "endpoint": ["method", "path"],
    "workflow": ["mermaid"], "screen": ["image"],
}

p = argparse.ArgumentParser()
p.add_argument("--out", default=str(ROOT / "project" / "docs"))
p.add_argument("--check", action="store_true")
a = p.parse_args()


errors, entries = [], []
base = get("JIRA_URL").rstrip("/")
for kind in KINDS:
    for f in sorted((CHANGELOG / kind).glob("*.json")):
        rel = f.relative_to(ROOT.parent)
        try:
            e = json.loads(f.read_text())
        except json.JSONDecodeError as ex:
            errors.append(f"{rel}: invalid JSON ({ex})")
            continue
        for field in ("date", "title", "sections"):
            if not e.get(field):
                errors.append(f"{rel}: missing '{field}'")
        if e.get("kind", kind) != kind:
            errors.append(f"{rel}: kind '{e.get('kind')}' but folder is '{kind}'")
        if e.get("date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", e["date"]):
            errors.append(f"{rel}: date must be YYYY-MM-DD")
        named = parse(f.stem)
        if not named:
            errors.append(f"{rel}: file name must be YYYY-MM-DD_<JIRA or slug>[_vN].json")
        elif e.get("date") and named[0] != e["date"]:
            errors.append(f"{rel}: date in the file name ({named[0]}) differs from \"date\" ({e['date']})")
        for si, s in enumerate(e.get("sections") or []):
            for bi, b in enumerate(s.get("blocks") or []):
                where = f"{rel}: sections[{si}].blocks[{bi}]"
                if b.get("type") not in BLOCKS:
                    errors.append(f"{where}: unknown type '{b.get('type')}' (known: {', '.join(BLOCKS)})")
                    continue
                missing = [x for x in BLOCKS[b["type"]] if x not in b]
                if missing:
                    errors.append(f"{where} ({b['type']}): missing {', '.join(missing)}")
                if b["type"] == "screen" and not (CHANGELOG / b["image"]).exists():
                    errors.append(f"{where} (screen): image not found: {CHANGELOG / b['image']}")
        e["kind"] = kind
        e["id"] = f"{kind}/{f.stem}"
        if e.get("jira") and base:
            e["jira_url"] = f"{base}/browse/{e['jira']}"
        entries.append(e)

if errors:
    print("\n".join("✗ " + x for x in errors))
    sys.exit(f"{len(errors)} errors, nothing built")
print(f"✓ {len(entries)} entries valid")
if a.check:
    sys.exit(0)

out = Path(a.out).resolve()
out.mkdir(parents=True, exist_ok=True)
for item in ("index.html", "blocks.html", "assets"):
    src, dst = SITE / item, out / item
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        shutil.copy2(src, dst)
if (CHANGELOG / "img").is_dir():
    shutil.copytree(CHANGELOG / "img", out / "img", dirs_exist_ok=True)

data = {"generated_at": datetime.now(timezone.utc).isoformat(), "entries": entries}
catalog = json.loads(CATALOG.read_text())
(out / "data.js").write_text(
    "window.DOCS_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n"
    + "window.DOCS_CATALOG = " + json.dumps(catalog, ensure_ascii=False) + ";\n")
if not (SITE / "assets" / "vendor" / "mermaid.min.js").exists():
    print("note: diagrams shown as text — run docs/vendor_fetch.py to get mermaid")
print(f"✓ built {os.path.relpath(out / 'index.html')}")
