"""Shared Sentry helpers: config, HTTP calls, issue lookup, short intro of an error, local ignore list. Stdlib only."""
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone

from common.env import ENV_FILE, PROJECT_DIR, get, missing

IGNORE_FILE = PROJECT_DIR / "sentry_ignore.json"


def load_cfg():
    m = missing("sentry")
    if m:
        sys.exit(f"sentry is not configured: missing {', '.join(m)} (token in {ENV_FILE}, org/project in .env "
                 f"or config.json)")
    org = get("SENTRY_ORG")
    return {
        # https://<org>.sentry.io works for both US and EU (de) orgs
        "url": (get("SENTRY_URL") or f"https://{org}.sentry.io").rstrip("/"),
        "token": get("SENTRY_TOKEN"),
        "org": org,
        "project": get("SENTRY_PROJECT"),
    }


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
        hint = {401: " (invalid token)", 403: " (token lacks scope: project:read, event:read, event:write)",
                404: " (wrong org/project/issue, or another region: set SENTRY_URL)"}.get(e.code, "")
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


def latest_event(cfg, issue):
    return call(cfg, "GET", f"/organizations/{cfg['org']}/issues/{issue['id']}/events/latest/")


def issue_link(cfg, issue):
    return issue.get("permalink") or f"{cfg['url']}/organizations/{cfg['org']}/issues/{issue['id']}/"


# ---- short intro: where it happens, how often, when last ----

def _parse(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")) if iso else None


def ago(iso):
    t = _parse(iso)
    if not t:
        return "?"
    s = int((datetime.now(timezone.utc) - t).total_seconds())
    for unit, n in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= n:
            return f"{s // n}{unit} ago"
    return "just now"


def where(issue, event=None):
    """(kind, value): kind is route / command / job / code. Uses the latest event when given."""
    event = event or {}
    tags = {t["key"]: t["value"] for t in event.get("tags", [])}
    tx = tags.get("transaction") or event.get("transaction") or ""
    for e in event.get("entries", []):
        if e.get("type") == "request":
            d = e.get("data") or {}
            method = d.get("method") or ""
            if tx.startswith("/"):  # route pattern (/users/{id}) when the SDK sends one
                return "route", f"{method} {tx}".strip()
            if re.match(r"(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS) /", tx):
                return "route", tx
            path = urllib.parse.urlsplit(d.get("url") or "").path or d.get("url") or ""
            # raw URL: replace ids so the same route always reads the same
            path = re.sub(r"/(?:[0-9a-fA-F]{8}-[0-9a-fA-F-]{27}|[0-9a-fA-F]{24,}|\d+)(?=/|$)", "/{id}", path)
            if path:
                return "route", f"{method} {path}".strip()
    if tx:
        if tx.startswith("/") or re.match(r"(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS) ", tx):
            return "route", tx
        if "\\" in tx or re.search(r"(Job|Handler|Listener|Consumer)\b", tx):
            return "job", tx
        if " " not in tx:  # artisan / bin/console / CLI command names: app:sync-users
            return "command", tx
    culprit = issue.get("culprit") or ""
    if culprit.startswith("/") or re.match(r"(GET|POST|PUT|PATCH|DELETE) /", culprit):
        return "route", culprit
    return "code", culprit or "unknown"


def frequency(issue):
    """'12 events in 2d (~6/day)' or 'once'."""
    count = int(issue.get("count") or 0)
    first = _parse(issue.get("firstSeen"))
    if count <= 1 or not first:
        return "once" if count == 1 else f"{count} events"
    days = max((datetime.now(timezone.utc) - first).total_seconds() / 86400, 1 / 24)
    per_day = count / days
    rate = (f"~{per_day / 24:.0f}/h" if per_day >= 48 else f"~{per_day:.0f}/day" if per_day >= 1
            else f"~{per_day * 7:.0f}/week")
    span = ago(issue.get("firstSeen")).replace(" ago", "")
    return f"{count} events in {span} ({rate})"


def intro(issue, event=None):
    """One line: 'Route `GET /forecast` · 12 events in 2d (~6/day) · last 5m ago · 3 users'."""
    kind, value = where(issue, event)
    label = {"route": "Route", "command": "Command", "job": "Job", "code": "In"}[kind]
    users = int(issue.get("userCount") or 0)
    parts = [f"{label} `{value[:120]}`", frequency(issue), f"last {ago(issue.get('lastSeen'))}"]
    if users:
        parts.append(f"{users} user{'s' if users != 1 else ''}")
    return " · ".join(parts)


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
