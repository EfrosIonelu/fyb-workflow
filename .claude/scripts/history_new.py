#!/usr/bin/env python3
"""Create a history folder from the templates and print its path.

usage: history_new.py --jira ENE-3 [--title "..."]          -> project/history/task-jira-ene-3/
       history_new.py --prompt-file p.txt [--title "..."]   -> project/history/prompt_2026-11-28_01/
An existing Jira folder is reused (a ticket has one folder); missing files are added, none overwritten.
"""
import argparse
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates" / "history"
HISTORY = ROOT / "project" / "history"
FILES = ["task.md", "plan.md", "review.md", "questions_and_responses.md"]

p = argparse.ArgumentParser()
g = p.add_mutually_exclusive_group(required=True)
g.add_argument("--jira")
g.add_argument("--prompt-file")
p.add_argument("--title", default="")
a = p.parse_args()

today = datetime.now().strftime("%Y-%m-%d")
try:
    branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip() or "-"
except OSError:
    branch = "-"

if a.jira:
    key = a.jira.upper()
    folder = HISTORY / f"task-jira-{key.lower()}"
    jira_url = ""
    env = ROOT / "project" / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("JIRA_URL="):
                jira_url = line.split("=", 1)[1].strip().rstrip("/")
    source = f"[{key}]({jira_url}/browse/{key})" if jira_url else key
    title = a.title or key
    files = FILES
else:
    n = 1
    while (HISTORY / f"prompt_{today}_{n:02d}").exists():
        n += 1
    folder = HISTORY / f"prompt_{today}_{n:02d}"
    source = "prompt (no Jira ticket)"
    title = a.title or folder.name
    files = ["prompt.md"] + FILES

values = {"{{date}}": today, "{{branch}}": branch, "{{title}}": title, "{{source}}": source,
          "{{prompt}}": Path(a.prompt_file).read_text().strip() if a.prompt_file else ""}
folder.mkdir(parents=True, exist_ok=True)
for name in files:
    target = folder / name
    if target.exists():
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
