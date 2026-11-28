#!/usr/bin/env python3
"""Open pull requests of GITHUB_REPO: number, author, Jira key, CI, link. Links only, no diff.

usage: mr_list.py [--state open|closed|all] [--limit 30]
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

from jira_api import ENV_FILE

for line in ENV_FILE.read_text().splitlines():
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())
token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPO")
if not token or not repo:
    sys.exit(f"Lipsesc GITHUB_TOKEN / GITHUB_REPO din {ENV_FILE}")
jira_key = re.compile(r"\b%s-\d+\b" % re.escape(os.environ.get("JIRA_PROJECT", "[A-Z][A-Z0-9]+")))


def gh(path):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}{path}", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"GitHub {e.code} {path}: {e.read().decode()[:300]}")


def ci(sha):
    runs = gh(f"/commits/{sha}/check-runs?per_page=50").get("check_runs", [])
    if not runs:
        return "-"
    if any(r["status"] != "completed" for r in runs):
        return "running"
    bad = [r for r in runs if r["conclusion"] not in ("success", "skipped", "neutral")]
    return "fail" if bad else "ok"


p = argparse.ArgumentParser()
p.add_argument("--state", default="open")
p.add_argument("--limit", type=int, default=30)
a = p.parse_args()

prs = gh(f"/pulls?state={a.state}&per_page={a.limit}&sort=updated&direction=desc")
if not prs:
    print(f"Niciun PR ({a.state}) în {repo}")
for pr in prs:
    keys = sorted(set(jira_key.findall(f"{pr['title']} {pr['head']['ref']} {pr.get('body') or ''}")))
    state = "draft" if pr.get("draft") else ("merged" if pr.get("merged_at") else pr["state"])
    print(f"#{pr['number']:<5} {state:<7} {ci(pr['head']['sha']):<7} {pr['user']['login'][:14]:<14} "
          f"{','.join(keys) or '-':<10} {pr['title'][:60]}")
    print(f"       {pr['html_url']}")
print(f"\n{len(prs)} PR-uri · https://github.com/{repo}/pulls")
