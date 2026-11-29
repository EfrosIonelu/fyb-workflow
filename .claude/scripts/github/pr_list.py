#!/usr/bin/env python3
"""Pull requests of GITHUB_REPO: number, state, CI, author, Jira key, link. Links only, no diff.

usage: github/pr_list.py [--state open|closed|all] [--limit 30]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from github.api import gh, jira_keys, load_cfg  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--state", default="open")
p.add_argument("--limit", type=int, default=30)
a = p.parse_args()
cfg = load_cfg()


def ci(sha):
    runs = gh(cfg, f"/commits/{sha}/check-runs?per_page=50").get("check_runs", [])
    if not runs:
        return "-"
    if any(r["status"] != "completed" for r in runs):
        return "running"
    bad = [r for r in runs if r["conclusion"] not in ("success", "skipped", "neutral")]
    return "fail" if bad else "ok"


prs = gh(cfg, f"/pulls?state={a.state}&per_page={a.limit}&sort=updated&direction=desc")
if not prs:
    print(f"No PRs ({a.state}) in {cfg['repo']}")
for pr in prs:
    keys = jira_keys(f"{pr['title']} {pr['head']['ref']} {pr.get('body') or ''}")
    state = "draft" if pr.get("draft") else ("merged" if pr.get("merged_at") else pr["state"])
    print(f"#{pr['number']:<5} {state:<7} {ci(pr['head']['sha']):<7} {pr['user']['login'][:14]:<14} "
          f"{','.join(keys) or '-':<10} {pr['head']['ref'][:22]:<22} → {pr['base']['ref']:<8} {pr['title'][:50]}")
    print(f"       {pr['html_url']}")
print(f"\n{len(prs)} PRs · https://github.com/{cfg['repo']}/pulls")
