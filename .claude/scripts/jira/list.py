#!/usr/bin/env python3
"""Short table of issues from JIRA_PROJECT.

usage: jira/list.py [--mine] [--open] [--jql "extra JQL"] [--limit 30]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jira.api import call, load_env  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--mine", action="store_true", help="only assigned to me")
p.add_argument("--open", action="store_true", help="exclude Done")
p.add_argument("--jql", default="")
p.add_argument("--limit", type=int, default=30)
a = p.parse_args()

cfg = load_env()
jql = [f'project = "{cfg["project"]}"']
if a.mine:
    jql.append("assignee = currentUser()")
if a.open:
    jql.append("statusCategory != Done")
if a.jql:
    jql.append(f"({a.jql})")
query = " AND ".join(jql) + " ORDER BY updated DESC"

res = call(cfg, "POST", "/rest/api/3/search/jql",
           {"jql": query, "maxResults": a.limit, "fields": ["summary", "status", "issuetype", "assignee"]})
issues = res.get("issues", [])
if not issues:
    print(f"No tickets for: {query}")
for i in issues:
    f = i["fields"]
    who = (f.get("assignee") or {}).get("displayName", "-")
    print(f"{i['key']:<9} {f['issuetype']['name'][:7]:<7} {f['status']['name'][:14]:<14} {who[:16]:<16} {f['summary'][:70]}")
print(f"\n{len(issues)} tickets · {cfg['url']}/issues/?jql=" + query.replace(" ", "%20").replace('"', "%22"))
