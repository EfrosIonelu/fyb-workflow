#!/usr/bin/env python3
"""Which integrations are configured in .claude/project/.env. Run it before using any Jira / Slack / Sentry /
GitHub skill: a service that is not configured is skipped, never replaced by something else.

usage: status.py                      table of all services + recommended plugins
       status.py jira                 exit 0 if Jira is configured, 1 if not (one line of output)
       status.py --decline graphify   the user doesn't want it: stop asking (saved for this user, all projects)
       status.py --undecline graphify ask again next time

Recommended plugins (ponytail, superpowers, graphify): "missing" means ask the user once to install them;
"declined" means the user said no: don't ask and work without it.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.env import NEEDS, base_branch, get, missing  # noqa: E402

DETAIL = {
    "jira": lambda: f"project {get('JIRA_PROJECT')} · {get('JIRA_URL')}",
    "slack": lambda: f"channel {get('SLACK_CHANNEL')}",
    "sentry": lambda: f"{get('SENTRY_ORG')}/{get('SENTRY_PROJECT')}",
    "github": lambda: f"{get('GITHUB_REPO')} · PRs into {base_branch()}",
}

HOME = Path.home() / ".claude"
DECLINED = HOME / "workflow-declined.json"  # per user, outside the project: a "no" holds in every project
PLUGINS = {
    "ponytail": "/plugin marketplace add DietrichGebert/ponytail  then  /plugin install ponytail@ponytail"
                "  (needs node on PATH)",
    "superpowers": "/plugin marketplace add obra/superpowers-marketplace  then  "
                   "/plugin install superpowers@superpowers-marketplace",
    "graphify": "uv tool install graphifyy && graphify install",
}


def installed(name):
    if name == "graphify":
        return shutil.which("graphify") is not None
    try:
        data = json.loads((HOME / "plugins" / "installed_plugins.json").read_text())
    except (OSError, json.JSONDecodeError):
        return False
    return any(k.split("@")[0] == name for k in data.get("plugins", data))


def declined():
    try:
        return json.loads(DECLINED.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


if len(sys.argv) == 3 and sys.argv[1] in ("--decline", "--undecline"):
    name, d = sys.argv[2].lower(), declined()
    if name not in PLUGINS:
        sys.exit(f"unknown plugin '{name}' (known: {', '.join(PLUGINS)})")
    if sys.argv[1] == "--decline":
        from datetime import date
        d[name] = str(date.today())
    else:
        d.pop(name, None)
    DECLINED.write_text(json.dumps(d, indent=2) + "\n")
    print(f"{name}: " + ("declined, won't ask again" if name in d else "will be asked again"))
    sys.exit(0)

if len(sys.argv) > 1:
    name = sys.argv[1].lower()
    if name not in NEEDS:
        sys.exit(f"unknown service '{name}' (known: {', '.join(NEEDS)})")
    m = missing(name)
    print(f"{name}: " + ("ok" if not m else "not configured (missing " + ", ".join(m) + ")"))
    sys.exit(1 if m else 0)

for name in NEEDS:
    m = missing(name)
    print(f"{name:<7} " + (f"ok       {DETAIL[name]()}" if not m else f"skip     missing {', '.join(m)}"))
print(f"{'git':<7} base branch for PRs: {base_branch()}")
d = declined()
for name, how in PLUGINS.items():
    state = ("ok" if installed(name) else f"declined {d[name]}" if name in d
             else f"missing  ask the user once to install: {how}")
    if name == "ponytail" and state == "ok" and not shutil.which("node"):
        state = "ok, but node is not on PATH: its hooks fail until Node.js is installed"
    print(f"{name:<12} {state}")
