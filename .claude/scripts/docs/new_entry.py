#!/usr/bin/env python3
"""Create a changelog entry from its template, with the right name, and print its path.

usage: docs/new_entry.py api --jira ENE-12               -> project/changelog/api/2026-12-06_ENE-12.json
       docs/new_entry.py concept --title "Import limits"  -> project/changelog/concept/2026-12-06_import-limits.json
       [--date 2026-12-05]                                 (default: today)
Name rule from common/names.py: YYYY-MM-DD_<JIRA or slug>, _v1, _v2 ... when taken.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import ROOT  # noqa: E402
from common.names import dated, slug  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("kind", choices=("frontend", "api", "concept"))
p.add_argument("--jira", default="")
p.add_argument("--title", default="")
p.add_argument("--date", default=date.today().isoformat())
a = p.parse_args()
if not a.jira and not a.title:
    sys.exit("give --jira ENE-12 or --title \"...\"")
date.fromisoformat(a.date)

entry = json.loads((ROOT / "templates" / "changelog" / f"{a.kind}.json").read_text())
entry["date"] = a.date
entry["jira"] = a.jira.upper()
if a.title:
    entry["title"] = a.title
if not a.jira:
    entry.pop("jira")

folder = ROOT / "project" / "changelog" / a.kind
folder.mkdir(parents=True, exist_ok=True)
path = dated(folder, a.jira.upper() or slug(a.title, "entry"), ".json", a.date)
path.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n")
print(path.relative_to(ROOT.parent))
