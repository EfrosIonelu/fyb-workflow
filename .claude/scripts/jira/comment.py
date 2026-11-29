#!/usr/bin/env python3
"""Add a comment to a Jira issue. Prints only the comment link.

usage: jira/comment.py ENE-3 --body-file comment.md
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jira.api import browse, call, load_env, md_to_adf  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("key")
p.add_argument("--body-file", required=True)
a = p.parse_args()

cfg = load_env()
c = call(cfg, "POST", f"/rest/api/3/issue/{a.key}/comment", {"body": md_to_adf(Path(a.body_file).read_text())})
print(f"✓ comment on {a.key}")
print(f"{browse(cfg, a.key)}?focusedCommentId={c['id']}")
