#!/usr/bin/env python3
"""Show one Sentry issue with its latest event: exception, in-app stack trace, request, tags.

  python3 sentry/issue.py READI-CORE-1A
  python3 sentry/issue.py 6123456789
  python3 sentry/issue.py "https://<org>.sentry.io/issues/6123456789/?project=..."
  python3 sentry/issue.py READI-CORE-1A --full     # all frames, not only in-app
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sentry.api import intro, is_ignored, issue_link, latest_event, load_cfg, load_ignored, resolve_issue  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("ref", help="issue id, short id or URL")
p.add_argument("--full", action="store_true")
a = p.parse_args()

cfg = load_cfg()
i = resolve_issue(cfg, a.ref)
ev = latest_event(cfg, i)

print(f"{i['shortId']}  [{i.get('level')}]  status: {i.get('status')}"
      + ("  (ignored locally)" if is_ignored(i, load_ignored()) else ""))
print(i.get("title", ""))
print(intro(i, ev))
print(f"count {i.get('count')} · users {i.get('userCount')} · first {i.get('firstSeen', '')[:16]} · last {i.get('lastSeen', '')[:16]}")
print(issue_link(cfg, i))

tags = {t["key"]: t["value"] for t in ev.get("tags", [])}
keep = ["environment", "release", "server_name", "url", "transaction", "user", "browser", "runtime"]
print("\nTags: " + " · ".join(f"{k}={tags[k]}" for k in keep if k in tags))

for entry in ev.get("entries", []):
    t, d = entry.get("type"), entry.get("data", {})
    if t == "exception":
        for ex in d.get("values", []):
            print(f"\n{ex.get('type')}: {ex.get('value')}")
            frames = (ex.get("stacktrace") or {}).get("frames") or []
            sel = frames if a.full else [f for f in frames if f.get("inApp")] or frames[-8:]
            for f in reversed(sel):
                print(f"  {f.get('filename') or f.get('module')}:{f.get('lineNo')} in {f.get('function')}")
                if f.get("context"):
                    for ln, code in f["context"]:
                        if ln == f.get("lineNo"):
                            print(f"      > {code.strip()}")
    elif t == "request":
        print(f"\nRequest: {d.get('method')} {d.get('url')}")
        if d.get("query"):
            print(f"  query: {d['query']}")
        if d.get("data"):
            print(f"  body: {str(d['data'])[:500]}")
    elif t == "message":
        print(f"\nMessage: {d.get('formatted') or d.get('message')}")

extra = ev.get("context") or {}
if extra:
    print("\nExtra: " + str(extra)[:800])
