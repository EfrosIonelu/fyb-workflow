#!/usr/bin/env python3
"""Mark a Sentry issue as resolved (after the fix is merged / deployed). Reopen with --unresolve.

  python3 sentry/resolve.py READI-STAGING-E4
  python3 sentry/resolve.py READI-STAGING-E4 --next-release   # resolved once the next release is seen
  python3 sentry/resolve.py READI-STAGING-E4 --unresolve
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sentry.api import call, issue_link, load_cfg, resolve_issue

p = argparse.ArgumentParser()
p.add_argument("ref", help="issue id, short id or URL")
p.add_argument("--next-release", action="store_true")
p.add_argument("--unresolve", action="store_true")
a = p.parse_args()

cfg = load_cfg()
i = resolve_issue(cfg, a.ref)
if a.unresolve:
    body = {"status": "unresolved"}
elif a.next_release:
    body = {"status": "resolved", "statusDetails": {"inNextRelease": True}}
else:
    body = {"status": "resolved"}
call(cfg, "PUT", f"/organizations/{cfg['org']}/issues/{i['id']}/", body=body)
print(f"{i['shortId']} -> {body['status']}{' (next release)' if a.next_release else ''}")
print(issue_link(cfg, i))
