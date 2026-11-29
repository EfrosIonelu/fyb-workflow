#!/usr/bin/env python3
"""Create a Jira issue in JIRA_PROJECT, assigned to the token owner. Prints only key + link.

usage: jira/create.py --type Task --summary "Title" --body-file description.md [--parent ENE-1]
       types: Task | Story | Bug | Epic | Sub-task (Sub-task needs --parent)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jira.api import browse, call, load_env, md_to_adf  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--type", default="Task")
p.add_argument("--summary", required=True)
p.add_argument("--body-file", required=True)
p.add_argument("--parent")
a = p.parse_args()

cfg = load_env()
me = call(cfg, "GET", "/rest/api/3/myself")["accountId"]
fields = {
    "project": {"key": cfg["project"]},
    "issuetype": {"name": a.type},
    "summary": a.summary,
    "description": md_to_adf(Path(a.body_file).read_text()),
    "assignee": {"accountId": me},
}
if a.parent:
    fields["parent"] = {"key": a.parent}

key = call(cfg, "POST", "/rest/api/3/issue", {"fields": fields})["key"]
print(f"✓ {key} · {a.type} · '{a.summary}'")
print(browse(cfg, key))
