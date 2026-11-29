#!/usr/bin/env python3
"""Which integrations are configured in .claude/project/.env. Run it before using any Jira / Slack / Sentry /
GitHub skill: a service that is not configured is skipped, never replaced by something else.

usage: status.py            table of all services
       status.py jira       exit 0 if Jira is configured, 1 if not (one line of output)
"""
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
