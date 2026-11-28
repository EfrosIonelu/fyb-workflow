"""Shared Sentry helpers: config, HTTP calls, issue lookup, local ignore list. Stdlib only."""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent / "project"
ENV_FILE = PROJECT_DIR / ".env"
CONFIG_FILE = PROJECT_DIR / "config.json"
IGNORE_FILE = PROJECT_DIR / "sentry_ignore.json"


def load_cfg():
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))
    conf = {}
    if CONFIG_FILE.exists():
        conf = json.loads(CONFIG_FILE.read_text()).get("sentry", {})
    org = os.environ.get("SENTRY_ORG") or conf.get("org", "")
    cfg = {
        # https://<org>.sentry.io works for both US and EU (de) orgs
        "url": (os.environ.get("SENTRY_URL") or conf.get("url") or f"https://{org}.sentry.io").rstrip("/"),
        "token": os.environ.get("SENTRY_TOKEN", ""),
        "org": org,
        "project": os.environ.get("SENTRY_PROJECT") or conf.get("project", ""),
    }
    missing = [k for k in ("token", "org", "project") if not cfg[k]]
    if missing:
        sys.exit(f"Lipsesc pentru Sentry: {', '.join('SENTRY_' + m.upper() for m in missing)} "
                 f"(token în {ENV_FILE}, org/project în .env sau {CONFIG_FILE})")
    return cfg


def call(cfg, method, path, body=None, query=None):
    url = cfg["url"] + "/api/0" + path
    if query:
        url += "?" + urllib.parse.urlencode(query, doseq=True)
    req = urllib.request.Request(
        url, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {cfg['token']}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        hint = {401: " (token invalid)", 403: " (token fără scope: project:read, event:read, event:write)",
                404: " (org/project/issue greșit sau altă regiune: SENTRY_URL)"}.get(e.code, "")
        sys.exit(f"Sentry {method} {path}: HTTP {e.code}{hint}\n{detail}")


def resolve_issue(cfg, ref):
    """Accepts a numeric id, a short id (READI-CORE-1A) or any Sentry issue URL. Returns the issue dict."""
    ref = ref.strip()
    m = re.search(r"/issues/(\d+)", ref)
    if m:
        ref = m.group(1)
    if ref.isdigit():
        return call(cfg, "GET", f"/organizations/{cfg['org']}/issues/{ref}/")
    res = call(cfg, "GET", f"/organizations/{cfg['org']}/shortids/{ref.upper()}/")
    return res["group"]


def fetch_issues(cfg, limit=25, period="14d", env=None, query="", sort="date", unresolved=True, extra=0):
    q = " ".join(x for x in ["is:unresolved" if unresolved else "", query] if x)
    params = {"query": q, "statsPeriod": period, "sort": sort, "limit": min(100, limit + extra)}
    if env:
        params["environment"] = env
    return call(cfg, "GET", f"/projects/{cfg['org']}/{cfg['project']}/issues/", query=params)


def issue_link(cfg, issue):
    return issue.get("permalink") or f"{cfg['url']}/organizations/{cfg['org']}/issues/{issue['id']}/"


# ---- local ignore list: issues stay in Sentry, we just skip them in our lists ----

def load_ignored():
    if IGNORE_FILE.exists():
        return json.loads(IGNORE_FILE.read_text())
    return []


def save_ignored(items):
    IGNORE_FILE.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n")


def is_ignored(issue, ignored):
    for it in ignored:
        if it.get("id") and str(it["id"]) == str(issue["id"]):
            return True
        if it.get("match") and it["match"].lower() in (issue.get("title", "") + " " + issue.get("culprit", "")).lower():
            return True
    return False


def ignore_entry(issue=None, match=None, reason=""):
    e = {"date": date.today().isoformat(), "reason": reason}
    if issue:
        e.update(id=str(issue["id"]), shortId=issue.get("shortId"), title=issue.get("title"))
    if match:
        e["match"] = match
    return e
