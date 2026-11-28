#!/usr/bin/env python3
"""Ignore Sentry issues. By default only locally (sentry_ignore.json): the issue stays untouched in Sentry,
our lists just skip it. --in-sentry also archives it in Sentry for everyone.

  python3 sentry_ignore.py READI-CORE-1A --reason "known, bot traffic"
  python3 sentry_ignore.py --match "Connection refused" --reason "local docker down"   # by title/culprit text
  python3 sentry_ignore.py READI-CORE-1A --in-sentry          # also archive in Sentry
  python3 sentry_ignore.py --list
  python3 sentry_ignore.py --remove READI-CORE-1A             # or the --match text
"""
import argparse
import sys

from sentry_api import call, ignore_entry, issue_link, load_cfg, load_ignored, resolve_issue, save_ignored

p = argparse.ArgumentParser()
p.add_argument("ref", nargs="?", help="issue id, short id or URL")
p.add_argument("--match", help="ignore every issue whose title/culprit contains this text")
p.add_argument("--reason", default="")
p.add_argument("--in-sentry", action="store_true", help="also set status=ignored (archived) in Sentry")
p.add_argument("--list", action="store_true")
p.add_argument("--remove", metavar="REF")
a = p.parse_args()

items = load_ignored()

if a.list:
    for it in items:
        what = it.get("shortId") or f"match '{it.get('match')}'"
        print(f"{what:<22} {it.get('date')}  {it.get('title') or ''}  {('- ' + it['reason']) if it.get('reason') else ''}")
    print(f"\n{len(items)} reguli")
    sys.exit()

if a.remove:
    r = a.remove.upper()
    keep = [it for it in items if r not in (str(it.get("id", "")), (it.get("shortId") or "").upper(), (it.get("match") or "").upper())]
    save_ignored(keep)
    print(f"Scos: {len(items) - len(keep)}")
    sys.exit()

if not a.ref and not a.match:
    p.error("dă un issue (id / short id / URL) sau --match")

if a.match:
    items.append(ignore_entry(match=a.match, reason=a.reason))
    save_ignored(items)
    print(f"Ignorat local: tot ce conține '{a.match}'")
    sys.exit()

cfg = load_cfg()
i = resolve_issue(cfg, a.ref)
if not any(str(it.get("id")) == str(i["id"]) for it in items):
    items.append(ignore_entry(issue=i, reason=a.reason))
    save_ignored(items)
print(f"Ignorat local: {i['shortId']} {i.get('title', '')[:100]}")
if a.in_sentry:
    call(cfg, "PUT", f"/organizations/{cfg['org']}/issues/{i['id']}/", body={"status": "ignored"})
    print(f"Arhivat și în Sentry: {issue_link(cfg, i)}")
