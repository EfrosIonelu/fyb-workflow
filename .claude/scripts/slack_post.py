#!/usr/bin/env python3
"""Post a message to SLACK_CHANNEL as the bot. Prints only the message link.

usage: slack_post.py "text"            (Slack mrkdwn: *bold*, `code`, <url|label>)
       slack_post.py --file mesaj.txt [--thread 1732790000.123456]
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from jira_api import ENV_FILE

for line in ENV_FILE.read_text().splitlines():
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())
token, channel = os.environ.get("SLACK_BOT_TOKEN"), os.environ.get("SLACK_CHANNEL")
if not token or not channel:
    sys.exit(f"Lipsesc SLACK_BOT_TOKEN / SLACK_CHANNEL din {ENV_FILE}")

p = argparse.ArgumentParser()
p.add_argument("text", nargs="?")
p.add_argument("--file")
p.add_argument("--thread")
a = p.parse_args()
text = Path(a.file).read_text() if a.file else a.text
if not text:
    sys.exit("Nimic de trimis")


def api(method, body):
    # form-encoded works for every Web API method (getPermalink rejects JSON bodies)
    data = urllib.parse.urlencode({k: str(v).lower() if isinstance(v, bool) else v for k, v in body.items()}).encode()
    req = urllib.request.Request(f"https://slack.com/api/{method}", data=data,
                                 headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if not res.get("ok"):
        sys.exit(f"Slack {method}: {res.get('error')}")
    return res


body = {"channel": channel.lstrip("#"), "text": text, "unfurl_links": False}
if a.thread:
    body["thread_ts"] = a.thread
res = api("chat.postMessage", body)
link = api("chat.getPermalink", {"channel": res["channel"], "message_ts": res["ts"]})["permalink"]
print(f"✓ trimis în #{channel.lstrip('#')} (ts {res['ts']})")
print(link)
