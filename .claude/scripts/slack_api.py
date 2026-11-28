"""Shared Slack helpers: .env loading, Web API calls, channel id lookup. Stdlib only."""
import json
import os
import sys
import urllib.parse
import urllib.request

from jira_api import ENV_FILE


def load_env():
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    token, channel = os.environ.get("SLACK_BOT_TOKEN"), os.environ.get("SLACK_CHANNEL")
    if not token or not channel:
        sys.exit(f"Missing SLACK_BOT_TOKEN / SLACK_CHANNEL in {ENV_FILE}")
    return token, channel.lstrip("#")


def api(token, method, body, soft=False):
    """Form-encoded call (works for every Web API method; getPermalink rejects JSON bodies).
    soft=True returns None on a Slack error instead of exiting."""
    data = urllib.parse.urlencode({k: str(v).lower() if isinstance(v, bool) else v for k, v in body.items()}).encode()
    req = urllib.request.Request(f"https://slack.com/api/{method}", data=data,
                                 headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if not res.get("ok"):
        if soft:
            return None
        hint = f" (missing scope: {res.get('needed')})" if res.get("error") == "missing_scope" else ""
        sys.exit(f"Slack {method}: {res.get('error')}{hint}")
    return res


def channel_id(token, channel):
    """SLACK_CHANNEL may be a name or an id (C…/G…). History calls need the id."""
    if channel[:1] in "CG" and channel[1:].isalnum() and channel.isupper():
        return channel
    cursor = ""
    while True:
        res = api(token, "conversations.list", {"types": "public_channel,private_channel", "limit": 1000,
                                                "exclude_archived": True, "cursor": cursor})
        for c in res["channels"]:
            if c["name"] == channel:
                return c["id"]
        cursor = res.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            sys.exit(f"Channel #{channel} not found (is the bot a member? put the C… id in SLACK_CHANNEL)")
