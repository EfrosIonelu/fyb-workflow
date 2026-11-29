#!/usr/bin/env python3
"""What a branch needs on deploy, found in its diff without the model: migrations, cron, workers, commands,
env keys, routes, dependencies. Used by the slack, jira, git-pr and changelog skills for the
"Deploy / setup" section, so the diff is searched once.

Compares the merge base with origin/<base> (or <base>) to the working tree: commits, uncommitted
changes and new untracked files. Patterns cover Laravel and Symfony; on other stacks fewer facts are found
and the model fills in the rest from the code.

usage: git/deploy_facts.py              plain text, empty sections left out
       git/deploy_facts.py --json       same facts as JSON
       git/deploy_facts.py --base dev   compare with another branch
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import base_branch  # noqa: E402


def git(*args):
    try:  # fixed prefixes and unquoted paths, whatever the user's git config says
        r = subprocess.run(["git", "-c", "core.quotepath=off", "-c", "diff.noprefix=false",
                            "-c", "diff.mnemonicPrefix=false", *args],
                           capture_output=True, encoding="utf-8", errors="replace", timeout=60)
    except subprocess.TimeoutExpired:
        sys.exit(f"git {' '.join(args)}: timed out")
    if r.returncode:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def first(m):
    return next(g for g in m.groups() if g) if m.groups() else m.group(0)


MIGRATION_PATH = re.compile(r"(^|/)(database/migrations|migrations)/.+\.(php|sql)$|(^|/)Version\d+\.php$")
DEPENDENCY_FILES = {
    "composer.json": "composer install", "composer.lock": "composer install",
    "package.json": "npm install (or yarn / pnpm)", "package-lock.json": "npm ci",
    "yarn.lock": "yarn install", "pnpm-lock.yaml": "pnpm install",
    "requirements.txt": "pip install -r requirements.txt", "pyproject.toml": "pip install / poetry install",
}
CODE_FILES = re.compile(r"\.(php|ya?ml|xml|json|neon|ini|conf)$|(^|/)crontab", re.I)
SKIP_DIRS = re.compile(r"(^|/)(tests?|vendor|node_modules|docs?|\.claude)/", re.I)
SECRET = re.compile(r"((?:token|secret|password|passwd|api[_-]?key|authorization)\s*[:=]\s*)\S+", re.I)
ENV_FILES = re.compile(r"(^|/)\.env(\.example|\.dist|\.sample|\.template)?$")
CRONTAB_LINE = re.compile(r"^\s*((@(hourly|daily|weekly|monthly|yearly|reboot))|([\d*/,\-]+\s+){4}[\d*/,\-]+)\s+\S")

# (section, file filter or None, regex over one added line); the first group that matched is the fact
LINE_RULES = [
    ("cron", None, re.compile(r"->((?:cron|every\w*|hourly\w*|daily\w*|twiceDaily\w*|weekly\w*|monthly\w*|twiceMonthly|"
                              r"quarterly\w*|yearly\w*|lastDayOfMonth|weekdays|weekends)\()")),
    ("cron", None, re.compile(r"#\[(AsCronTask\([^\]]*\)|AsPeriodicTask\([^\]]*\))")),
    ("cron", None, re.compile(r"(RecurringMessage::\w+\([^;]*)")),
    ("workers", None, re.compile(r"(implements\s+[\w\\, ]*ShouldQueue)")),
    ("workers", None, re.compile(r"(#\[AsMessageHandler[^\]]*\])")),
    ("workers", None, re.compile(r"(->onQueue\(['\"][^'\"]+['\"]\)|\$queue\s*=\s*['\"][^'\"]+['\"])")),
    ("workers", re.compile(r"messenger\.ya?ml$"), re.compile(r"^\s*(\w+):\s*['\"]?%env\(MESSENGER_TRANSPORT")),
    ("commands", None, re.compile(r"#\[AsCommand\(\s*(?:name:\s*)?['\"]([^'\"]+)['\"]")),
    ("commands", None, re.compile(r"\$signature\s*=\s*['\"]([^'\" ]+)")),
    ("routes", None, re.compile(r"Route::(get|post|put|patch|delete|any|match|resource|apiResource)\(\s*['\"]([^'\"]+)['\"]")),
    ("routes", None, re.compile(r"#\[Route\(\s*(?:path:\s*)?['\"]([^'\"]+)['\"][^\]]*\]")),
]


def scan(added_files, added_lines, changed_files):
    facts = {k: [] for k in ("migrations", "cron", "workers", "commands", "env", "routes", "dependencies")}

    def add(section, value):
        if value not in facts[section]:
            facts[section].append(value)

    for f in added_files:
        if MIGRATION_PATH.search(f):
            add("migrations", f)
    for f in changed_files:
        name = Path(f).name
        if name in DEPENDENCY_FILES:
            add("dependencies", f"{f} changed → {DEPENDENCY_FILES[name]}")

    for f, line in added_lines:
        if ENV_FILES.search(f):
            m = re.match(r"\s*(?:export\s+)?([A-Z][A-Z0-9_]*)\s*=", line)
            if m:
                add("env", f"{m.group(1)} (new in {f})")  # key only, never the value
            continue
        if SKIP_DIRS.search(f) or not CODE_FILES.search(f):
            continue
        if "crontab" in f.lower() and CRONTAB_LINE.match(line):
            masked = SECRET.sub(r"\1***", line.strip())
            add("cron", f"{masked}  ({f})")
            continue
        for section, file_filter, rx in LINE_RULES:
            if file_filter and not file_filter.search(f):
                continue
            m = rx.search(line)
            if not m:
                continue
            if section == "routes" and m.lastindex == 2:
                value = f"{m.group(1).upper()} {m.group(2)}"
            elif section == "routes" and "methods" in line:
                methods = re.search(r"methods:\s*\[([^\]]*)\]", line)
                value = f"{methods.group(1).replace(chr(39), '').replace(chr(34), '').strip() if methods else ''} {first(m)}".strip()
            elif section == "cron":
                value = SECRET.sub(r"\1***", line.strip())[:120]  # the whole line: command + schedule
            else:
                value = first(m)
            add(section, f"{value}  ({f})")
    return {k: v for k, v in facts.items() if v}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", help="branch to compare with (default: the project base branch)")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    os.chdir(git("rev-parse", "--show-toplevel").strip())  # diff paths are relative to the repo root
    base = a.base or base_branch()
    ref = f"origin/{base}" if subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"origin/{base}"],
                                             capture_output=True).returncode == 0 else base
    mb = git("merge-base", ref, "HEAD").strip()

    added_files, changed_files, added_lines = [], [], []
    for row in git("diff", "--name-status", mb).splitlines():
        status, *paths = row.split("\t")
        changed_files.append(paths[-1])
        if status.startswith("A"):
            added_files.append(paths[-1])

    current, in_hunk = None, False
    for line in git("diff", "-U0", "--no-color", "--no-ext-diff", "--src-prefix=a/", "--dst-prefix=b/", mb).splitlines():
        if line.startswith("diff --git "):
            current, in_hunk = None, False
        elif not in_hunk and line.startswith("+++ "):
            current = line[6:].rstrip("\t") if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            in_hunk = True
        elif in_hunk and line.startswith("+") and current:
            added_lines.append((current, line[1:]))

    for f in git("ls-files", "--others", "--exclude-standard").splitlines():  # new, not yet staged
        added_files.append(f)
        changed_files.append(f)
        try:
            if Path(f).stat().st_size <= 512_000:
                added_lines += [(f, l) for l in Path(f).read_text(errors="ignore").splitlines()]
        except OSError:
            pass

    facts = scan(added_files, added_lines, changed_files)
    if a.json:
        print(json.dumps({"base": ref, "facts": facts}, indent=2))
        return
    if not facts:
        print(f"No deploy facts found (compared with {ref}).")
        return
    print(f"Deploy facts (compared with {ref}):")
    for section, items in facts.items():
        print(f"\n{section.capitalize()}:")
        for item in items:
            print(f"  - {item}")


if __name__ == "__main__":
    main()
