#!/usr/bin/env python3
"""Dump SLACK_CHANNEL messages as compact text, oldest first, thread replies indented.
Input for a channel summary. Read-only.

usage: slack/history.py --since-last-summary      (default: everything after the last "*Channel summary" post)
       slack/history.py --days 7
       slack/history.py --since 2026-11-01 [--until 2026-11-28]
       add --no-threads to skip replies

Bot token scopes: channels:history (groups:history for private), channels:read, users:read.
"""
import argparse
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from slack.api import api, channel_id, load_env  # noqa: E402

SUMMARY_MARK = "*Channel summary"

p = argparse.ArgumentParser()
g = p.add_mutually_exclusive_group()
g.add_argument("--since", help="YYYY-MM-DD")
g.add_argument("--days", type=int)
g.add_argument("--since-last-summary", action="store_true")
p.add_argument("--until", help="YYYY-MM-DD (inclusive)")
p.add_argument("--no-threads", action="store_true")
a = p.parse_args()

token, channel = load_env()
cid = channel_id(token, channel)


def ts_of(day):
    return str(datetime.strptime(day, "%Y-%m-%d").timestamp())


def history(**extra):
    msgs, cursor = [], ""
    while True:
        res = api(token, "conversations.history", {"channel": cid, "limit": 200, "cursor": cursor, **extra})
        msgs += res["messages"]
        cursor = res.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            return msgs


oldest = "0"
if a.since:
    oldest = ts_of(a.since)
elif a.days:
    oldest = str((datetime.now() - timedelta(days=a.days)).timestamp())
latest = ts_of(a.until) if a.until else None
if latest:
    latest = str(float(latest) + 86400)

params = {"oldest": oldest, **({"latest": latest} if latest else {})}
messages = history(**params)  # newest first

if a.since_last_summary or not (a.since or a.days):
    for i, m in enumerate(messages):
        if m.get("text", "").startswith(SUMMARY_MARK):
            print(f"# after previous summary of {datetime.fromtimestamp(float(m['ts'])):%Y-%m-%d %H:%M}")
            messages = messages[:i]
            break

messages = [m for m in reversed(messages) if m.get("subtype") not in ("channel_join", "channel_leave")]
if not messages:
    sys.exit("No messages in this period.")

names = {}


def who(m):
    if m.get("bot_profile"):
        return m["bot_profile"].get("name", "bot")
    uid = m.get("user", "?")
    if uid not in names:
        res = api(token, "users.info", {"user": uid}, soft=True)
        prof = (res or {}).get("user", {}).get("profile", {})
        names[uid] = prof.get("display_name") or prof.get("real_name") or uid
    return names[uid]


def clean(text):
    text = re.sub(r"<@(U\w+)>", lambda x: "@" + who({"user": x.group(1)}), text)
    text = re.sub(r"<(https?://[^|>]+)\|([^>]+)>", r"\2 (\1)", text)
    return re.sub(r"<(https?://[^>]+)>", r"\1", text)


def line(m, indent=""):
    when = datetime.fromtimestamp(float(m["ts"]))
    body = clean(m.get("text", "")).replace("\n", "\n" + indent + "    ")
    files = " ".join(f"[file: {f.get('name')}]" for f in m.get("files", []))
    print(f"{indent}{when:%Y-%m-%d %H:%M} {who(m)}: {body} {files}".rstrip())


print(f"# #{channel}: {len(messages)} messages")
for m in messages:
    line(m)
    if not a.no_threads and m.get("reply_count"):
        replies = api(token, "conversations.replies", {"channel": cid, "ts": m["ts"], "limit": 200})["messages"]
        for r in replies[1:]:
            line(r, "    ↳ ")
