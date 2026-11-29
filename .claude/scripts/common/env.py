"""Shared paths, .env loading and "is this integration configured?" checks. Stdlib only.

Every script starts with:
    import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
so that `from common.env import ...`, `from jira.api import ...` work from any working directory.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # .claude/
PROJECT_DIR = ROOT / "project"
ENV_FILE = PROJECT_DIR / ".env"
CONFIG_FILE = PROJECT_DIR / "config.json"
TEMPLATES = ROOT / "templates"

NEEDS = {
    "jira": ["JIRA_URL", "JIRA_EMAIL", "JIRA_TOKEN", "JIRA_PROJECT"],
    "slack": ["SLACK_BOT_TOKEN", "SLACK_CHANNEL"],
    "sentry": ["SENTRY_TOKEN", "SENTRY_ORG", "SENTRY_PROJECT"],
    "github": ["GITHUB_TOKEN", "GITHUB_REPO"],
}
# values copied from .env.example that were never filled in
PLACEHOLDERS = {"xoxb-", "https://your-company.atlassian.net"}
_loaded = False


def load_env():
    global _loaded
    if not _loaded and ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    _loaded = True
    return os.environ


def config(section=None):
    data = json.loads(CONFIG_FILE.read_text()) if CONFIG_FILE.exists() else {}
    return data.get(section, {}) if section else data


def get(key, default=""):
    load_env()
    v = os.environ.get(key, "")
    if v and v not in PLACEHOLDERS:
        return v
    if key in ("SENTRY_ORG", "SENTRY_PROJECT", "SENTRY_URL"):  # may live in config.json
        return config("sentry").get(key.split("_", 1)[1].lower(), "") or default
    return default


def missing(service):
    return [k for k in NEEDS[service] if not get(k)]


def require(service):
    m = missing(service)
    if m:
        sys.exit(f"{service} is not configured: missing {', '.join(m)} in {ENV_FILE} (see .env.example)")


def base_branch():
    """Branch the pull requests go into."""
    return get("GIT_BASE_BRANCH") or config("git").get("base_branch") or "master"
