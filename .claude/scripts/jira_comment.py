#!/usr/bin/env python3
"""Add a comment to a Jira issue. Prints only the comment link.

usage: jira_comment.py ENE-3 --body-file comentariu.md
"""
import argparse
from pathlib import Path

from jira_api import browse, call, load_env, md_to_adf

p = argparse.ArgumentParser()
p.add_argument("key")
p.add_argument("--body-file", required=True)
a = p.parse_args()

cfg = load_env()
c = call(cfg, "POST", f"/rest/api/3/issue/{a.key}/comment", {"body": md_to_adf(Path(a.body_file).read_text())})
print(f"✓ comentariu pe {a.key}")
print(f"{browse(cfg, a.key)}?focusedCommentId={c['id']}")
