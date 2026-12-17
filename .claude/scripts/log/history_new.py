#!/usr/bin/env python3
"""Create a history folder from the templates and print its path.

usage: log/history_new.py --jira ENE-3 --prompt-file p.txt [--title "..."]   -> project/history/2026-12-06_ENE-3/
       log/history_new.py --prompt-file p.txt [--title "..."]                -> project/history/2026-12-06_<title-slug>/
       log/history_new.py --folder 2026-12-06_<name> --prompt-file p.txt     -> adds a later prompt to that folder
The prompt goes into prompt.md word for word. When prompt.md is already there, it is added below with the date and time.
Names follow common/names.py: YYYY-MM-DD_<text>, _v1, _v2 ... when taken. The date is the day the work started.
An existing Jira folder (any date) is reused: a ticket has one folder; missing files are added, none overwritten.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import ROOT, get  # noqa: E402
from common.names import dated, parse, slug  # noqa: E402

TEMPLATES = ROOT / "templates" / "history"
HISTORY = ROOT / "project" / "history"
FILES = ["task.md", "plan.md", "review.md", "questions_and_responses.md"]

p = argparse.ArgumentParser()
g = p.add_mutually_exclusive_group()
g.add_argument("--jira")
g.add_argument("--folder", help="an existing history folder, for a later prompt on the same work")
p.add_argument("--prompt-file", required=True)
p.add_argument("--title", default="")
a = p.parse_args()
prompt = Path(a.prompt_file).read_text().strip()
if not prompt:
    sys.exit("The prompt file is empty.")

today = datetime.now().strftime("%Y-%m-%d")
try:
    branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip() or "-"
except OSError:
    branch = "-"

if a.folder:
    folder = HISTORY / Path(a.folder).name
    if not folder.is_dir():
        sys.exit(f"No such history folder: {folder.name}")
    source, title, files = "", a.title or folder.name, ["prompt.md"]
elif a.jira:
    key = a.jira.upper()
    existing = sorted(f for f in HISTORY.glob("*") if f.is_dir() and (parse(f.name) or (0, ""))[1] == key)
    folder = existing[0] if existing else dated(HISTORY, key, day=today)
    jira_url = get("JIRA_URL").rstrip("/")
    source = f"[{key}]({jira_url}/browse/{key})" if jira_url else key
    title = a.title or key
    files = ["prompt.md"] + FILES
else:
    folder = dated(HISTORY, slug(a.title), day=today)
    source = "prompt (no Jira ticket)"
    title = a.title or folder.name
    files = ["prompt.md"] + FILES

values = {"{{date}}": today, "{{branch}}": branch, "{{title}}": title, "{{source}}": source,
          "{{prompt}}": prompt}
folder.mkdir(parents=True, exist_ok=True)
for name in files:
    target = folder / name
    if target.exists():
        if name == "prompt.md" and not target.read_text().rstrip().endswith(prompt):  # not twice when run again
            with target.open("a") as f:
                f.write(f"\n## {datetime.now():%Y-%m-%d %H:%M}\n\n{prompt}\n")
        continue
    text = (TEMPLATES / name).read_text()
    for k, v in values.items():
        text = text.replace(k, v)
    target.write_text(text)

meta = folder / ".meta.json"
if not meta.exists():
    meta.write_text(json.dumps({
        "started_at": datetime.now(timezone.utc).isoformat(),
        "session_id": os.environ.get("CLAUDE_CODE_SESSION_ID", ""),
        "branch": branch,
    }, indent=2) + "\n")
print(folder.relative_to(ROOT.parent))
