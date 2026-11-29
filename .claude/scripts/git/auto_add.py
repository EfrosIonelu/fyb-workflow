#!/usr/bin/env python3
"""PostToolUse hook: stage new files under .claude/ that git does not ignore, so they are never forgotten.

Runs after Write / Edit / Bash. Only `git add` (staging), never a commit. Files in .gitignore
(.env, settings.local.json, ...) are skipped by git itself. Outside a git repo it does nothing.

usage (from .claude/settings.json): python3 "$CLAUDE_PROJECT_DIR/.claude/scripts/git/auto_add.py"
"""
import json
import os
import subprocess
import sys


def git(*args):
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True, text=True, timeout=15)


def main():
    sys.stdin.read()  # hook payload, not needed
    os.chdir(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    if git("rev-parse", "--is-inside-work-tree").returncode:
        return
    new = [f for f in git("ls-files", "--others", "--exclude-standard", "-z", "--", ".claude").stdout.split("\0") if f]
    if not new or git("add", "--", *new).returncode:
        return
    shown = ", ".join(new[:3]) + (f" (+{len(new) - 3} more)" if len(new) > 3 else "")
    print(json.dumps({"systemMessage": f"git add: {shown}"}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a hook must never break the session
        pass
