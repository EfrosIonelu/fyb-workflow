#!/usr/bin/env python3
"""Open a pull request from the current branch into the base branch (GIT_BASE_BRANCH, default master).
The branch must already be pushed. If an open PR for this branch exists, it is printed and nothing is created.
Prints only two lines: the PR and its link.

usage: github/pr_create.py --title "ENE-1 Patient import API" --body-file pr.md [--base master] [--head <branch>] [--draft]
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import base_branch  # noqa: E402
from github.api import gh, load_cfg  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--title", required=True)
p.add_argument("--body-file", required=True)
p.add_argument("--base", default=base_branch())
p.add_argument("--head")
p.add_argument("--draft", action="store_true")
a = p.parse_args()

head = a.head or subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
if not head:
    sys.exit("Not on a branch (detached HEAD): pass --head")
if head == a.base:
    sys.exit(f"You are on the base branch '{a.base}': switch to the feature / hotfix branch first")

cfg = load_cfg()
owner = cfg["repo"].split("/")[0]
existing = gh(cfg, f"/pulls?state=open&head={owner}:{head}")
if existing:
    pr = existing[0]
    print(f"= PR #{pr['number']} already open · {head} → {pr['base']['ref']} · '{pr['title']}'")
    print(pr["html_url"])
    sys.exit(0)

pr = gh(cfg, "/pulls", "POST", {"title": a.title, "head": head, "base": a.base,
                                "body": Path(a.body_file).read_text(), "draft": a.draft})
print(f"✓ PR #{pr['number']} · {head} → {a.base} · '{a.title}'")
print(pr["html_url"])
