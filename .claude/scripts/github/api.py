"""Shared GitHub helpers: config and REST calls. Stdlib only."""
import json
import re
import sys
import urllib.error
import urllib.request

from common.env import get, require


def load_cfg():
    require("github")
    return {"token": get("GITHUB_TOKEN"), "repo": get("GITHUB_REPO")}


def gh(cfg, path, method="GET", body=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{cfg['repo']}{path}", method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {cfg['token']}", "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"GitHub {e.code} {method} {path}: {e.read().decode()[:300]}")


def jira_keys(text):
    """Jira keys in a title / branch / body. Branches use ENE_1, titles ENE-1: both are found, returned as ENE-1."""
    project = get("JIRA_PROJECT") or "[A-Z][A-Z0-9]+"
    return sorted({k.replace("_", "-") for k in re.findall(r"\b%s[-_]\d+\b" % project, text)})
