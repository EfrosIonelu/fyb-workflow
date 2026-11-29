#!/usr/bin/env python3
"""List the latest Sentry issues of the project, skipping the locally ignored ones.

  python3 sentry/list.py                       # last 25 unresolved, newest first
  python3 sentry/list.py --limit 50 --period 24h
  python3 sentry/list.py --env sandbox --query "level:error"
  python3 sentry/list.py --all                 # include resolved / archived
  python3 sentry/list.py --show-ignored        # also show the locally ignored ones (marked)
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sentry.api import ago, fetch_issues, frequency, is_ignored, issue_link, load_cfg, load_ignored  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--limit", type=int, default=25)
p.add_argument("--period", default="14d", help="statsPeriod: 1h, 24h, 7d, 14d, 90d")
p.add_argument("--env", help="Sentry environment (prod, sandbox, dev...)")
p.add_argument("--query", default="", help="extra Sentry search, e.g. 'level:error'")
p.add_argument("--sort", default="date", choices=["date", "new", "freq", "user"])
p.add_argument("--all", action="store_true", help="not only unresolved")
p.add_argument("--show-ignored", action="store_true")
p.add_argument("--json", action="store_true", help="machine output (used by other scripts)")
a = p.parse_args()

cfg = load_cfg()
ignored = load_ignored()
issues = fetch_issues(cfg, limit=a.limit, period=a.period, env=a.env, query=a.query, sort=a.sort,
                      unresolved=not a.all, extra=len(ignored))
if a.json:
    keep = [i for i in issues if a.show_ignored or not is_ignored(i, ignored)][:a.limit]
    print(json.dumps(keep, indent=2))
    raise SystemExit
shown = hidden = 0
for i in issues:
    ign = is_ignored(i, ignored)
    if ign and not a.show_ignored:
        hidden += 1
        continue
    if shown >= a.limit:
        break
    shown += 1
    mark = " [IGNORED]" if ign else ""
    print(f"{i['shortId']:<18} {i.get('level', ''):<7} {frequency(i)} · last {ago(i.get('lastSeen'))}{mark}")
    print(f"    {i.get('title', '')[:140]}")
    if i.get("culprit"):
        print(f"    at {i['culprit'][:140]}")
    print(f"    {issue_link(cfg, i)}")
print(f"\n{shown} issues" + (f", {hidden} locally ignored hidden" if hidden else ""))
