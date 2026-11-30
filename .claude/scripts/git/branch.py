#!/usr/bin/env python3
"""Name (and optionally create) the branch for a piece of work. Every task gets its own branch.

  Jira ticket  -> feature/ENE_1        taken? -> feature/ENE_1_v1, feature/ENE_1_v2, ...
  bug, no ticket -> hotfix/20261201    taken? -> hotfix/20261201_v1, ...

A name is taken when it exists locally or on origin. Existing branches are never reused.

usage: git/branch.py ENE-1               print the name to use
       git/branch.py --hotfix            print the hotfix name for today
       git/branch.py ENE-1 --create      fetch, then create it from origin/<base> and switch to it
       git/branch.py --base              print the base branch (GIT_BASE_BRANCH, default master)
"""
import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import base_branch  # noqa: E402


def git(*args, check=False, timeout=30):
    r = subprocess.run(["git", *args], capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


p = argparse.ArgumentParser()
p.add_argument("key", nargs="?", help="Jira key, e.g. ENE-1")
p.add_argument("--hotfix", action="store_true")
p.add_argument("--create", action="store_true")
p.add_argument("--base", action="store_true", help="only print the base branch")
a = p.parse_args()

base = base_branch()
if a.base:
    print(base)
    sys.exit(0)
if bool(a.key) == a.hotfix:
    p.error("give a Jira key or --hotfix (one of them)")

stem = f"hotfix/{date.today():%Y%m%d}" if a.hotfix else f"feature/{a.key.upper().replace('-', '_')}"

if a.create:
    git("fetch", "--prune", "origin", timeout=60)
taken = set(git("for-each-ref", "--format=%(refname:short)", "refs/heads").stdout.split())
taken |= {b.removeprefix("origin/") for b in
          git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin").stdout.split()}
try:  # also what is on origin but not fetched yet
    out = git("ls-remote", "--heads", "origin", timeout=15).stdout
    taken |= {line.split("refs/heads/", 1)[1] for line in out.splitlines() if "refs/heads/" in line}
except subprocess.TimeoutExpired:
    pass

name, n = stem, 0
while name in taken:
    n += 1
    name = f"{stem}_v{n}"

if not a.create:
    print(name)
    sys.exit(0)

start = f"origin/{base}" if git("rev-parse", "--verify", "--quiet", f"origin/{base}").returncode == 0 else base
dirty = bool(git("status", "--porcelain").stdout.strip())
# --no-track: without it the new branch tracks origin/<base>, and a plain `git push` lands on the base branch
git("switch", "--no-track", "-c", name, start, check=True)
git("branch", "--unset-upstream")  # a deleted branch with the same name can leave its upstream in .git/config
print(f"✓ on {name} (from {start}, PRs go into {base})")
print(f"  first push: git push -u origin {name}")
if dirty:
    print("note: uncommitted changes were carried over to the new branch")
