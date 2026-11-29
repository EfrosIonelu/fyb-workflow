#!/usr/bin/env python3
"""Post a message to SLACK_CHANNEL as the bot. Prints only the message link.

usage: slack/post.py "text"            (Slack mrkdwn: *bold*, `code`, <url|label>)
       slack/post.py --file message.txt [--thread 1732790000.123456]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from slack.api import api, load_env  # noqa: E402

token, channel = load_env()

p = argparse.ArgumentParser()
p.add_argument("text", nargs="?")
p.add_argument("--file")
p.add_argument("--thread")
a = p.parse_args()
text = Path(a.file).read_text() if a.file else a.text
if not text:
    sys.exit("Nothing to send")

body = {"channel": channel, "text": text, "unfurl_links": False}
if a.thread:
    body["thread_ts"] = a.thread
res = api(token, "chat.postMessage", body)
link = api(token, "chat.getPermalink", {"channel": res["channel"], "message_ts": res["ts"]})["permalink"]
print(f"✓ posted to #{channel} (ts {res['ts']})")
print(link)
