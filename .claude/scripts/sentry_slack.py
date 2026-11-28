#!/usr/bin/env python3
"""Post the latest Sentry errors to SLACK_CHANNEL as a readable Block Kit card: header, summary,
one block per error (level, title, where, count, last seen, short explanation, link).

  python3 sentry_slack.py --env sandbox --period 24h --notes notes.json --dry-run   # preview, posts nothing
  python3 sentry_slack.py --env sandbox --period 24h --notes notes.json             # post

notes.json (optional, written by Claude, English):
  {"summary": "Two new errors on sandbox, both in the weather API ...",
   "issues": {"READI-STAGING-E4": "Off-by-one in the forecast loop; asks for one day too many.", ...}}
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from sentry_api import fetch_issues, is_ignored, issue_link, load_cfg, load_ignored

LEVEL = {"fatal": ":black_circle:", "error": ":red_circle:", "warning": ":large_orange_circle:",
         "info": ":large_blue_circle:", "debug": ":white_circle:"}
MAX_ISSUES = 20  # Slack allows 50 blocks per message


def ago(iso):
    if not iso:
        return "?"
    d = datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))
    s = int(d.total_seconds())
    for unit, n in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= n:
            return f"{s // n}{unit} ago"
    return "just now"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


p = argparse.ArgumentParser()
p.add_argument("--limit", type=int, default=10)
p.add_argument("--period", default="24h")
p.add_argument("--env")
p.add_argument("--query", default="")
p.add_argument("--notes", help="JSON with summary + per-issue explanation")
p.add_argument("--only", nargs="*", help="only these short ids")
p.add_argument("--thread")
p.add_argument("--dry-run", action="store_true", help="print the message and the blocks, do not post")
a = p.parse_args()

cfg = load_cfg()
ignored = load_ignored()
notes = json.loads(Path(a.notes).read_text()) if a.notes else {}
issues = [i for i in fetch_issues(cfg, limit=a.limit, period=a.period, env=a.env, query=a.query,
                                  extra=len(ignored)) if not is_ignored(i, ignored)]
if a.only:
    want = {x.upper() for x in a.only}
    issues = [i for i in issues if i["shortId"].upper() in want]
issues = issues[:min(a.limit, MAX_ISSUES)]
if not issues:
    sys.exit("Nicio eroare de trimis (după filtre și ignorate).")

total = sum(int(i.get("count") or 0) for i in issues)
users = sum(int(i.get("userCount") or 0) for i in issues)
scope = f"{cfg['project']}" + (f" · {a.env}" if a.env else "") + f" · last {a.period}"
title = f"Sentry: {len(issues)} open error{'s' if len(issues) != 1 else ''} · {scope}"

blocks = [
    {"type": "header", "text": {"type": "plain_text", "text": title[:150]}},
    {"type": "context", "elements": [{"type": "mrkdwn", "text":
        f"*{total}* events · *{users}* users affected · <{cfg['url']}/issues/?project={issues[0]['project']['id']}&query=is%3Aunresolved"
        + (f"&environment={a.env}" if a.env else "") + "|Open in Sentry>"}]},
]
if notes.get("summary"):
    blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": notes["summary"]}})
blocks.append({"type": "divider"})

for i in issues:
    link = issue_link(cfg, i)
    head = f"{LEVEL.get(i.get('level'), ':red_circle:')} *<{link}|{i['shortId']}>*  {esc(i.get('title', ''))[:200]}"
    lines = [head]
    if i.get("culprit"):
        lines.append(f"`{esc(i['culprit'])[:120]}`")
    note = (notes.get("issues") or {}).get(i["shortId"])
    if note:
        lines.append(f"_{esc(note)}_")
    blocks.append({
        "type": "section",
        "text": {"type": "mrkdwn", "text": "\n".join(lines)[:2900]},
        "accessory": {"type": "button", "text": {"type": "plain_text", "text": "View"}, "url": link},
    })
    blocks.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
        f"x{i.get('count')} events · {i.get('userCount') or 0} users · first {ago(i.get('firstSeen'))}"
        f" · last {ago(i.get('lastSeen'))}"}]})

fallback = title + "\n" + "\n".join(f"{i['shortId']} {i.get('title', '')} {issue_link(cfg, i)}" for i in issues)

if a.dry_run:
    print(fallback)
    print("\n--- blocks ---")
    print(json.dumps(blocks, indent=1, ensure_ascii=False))
    sys.exit()

from slack_api import api, load_env  # noqa: E402  (only needed when posting)

token, channel = load_env()
body = {"channel": channel, "text": fallback, "blocks": json.dumps(blocks), "unfurl_links": False}
if a.thread:
    body["thread_ts"] = a.thread
res = api(token, "chat.postMessage", body)
link = api(token, "chat.getPermalink", {"channel": res["channel"], "message_ts": res["ts"]})["permalink"]
print(f"✓ posted to #{channel} (ts {res['ts']})")
print(link)
