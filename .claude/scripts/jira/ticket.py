#!/usr/bin/env python3
"""Compact view of one issue: fields, description and last comments as plain text.

usage: jira/ticket.py ENE-3 [--comments 5]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jira.api import browse, call, load_env  # noqa: E402


def text(node):
    if not node:
        return ""
    if node.get("type") == "text":
        return node.get("text", "")
    sep = "\n" if node.get("type") in ("doc", "bulletList", "orderedList") else ""
    body = sep.join(text(c) for c in node.get("content", []))
    if node.get("type") == "listItem":
        return "- " + body
    if node.get("type") in ("paragraph", "heading", "codeBlock"):
        return body + "\n"
    return body


p = argparse.ArgumentParser()
p.add_argument("key")
p.add_argument("--comments", type=int, default=5)
a = p.parse_args()

cfg = load_env()
f = call(cfg, "GET", f"/rest/api/3/issue/{a.key}?fields=summary,status,issuetype,assignee,reporter,priority,description,comment")["fields"]
name = lambda u: (u or {}).get("displayName", "-")
print(f"{a.key} · {f['issuetype']['name']} · {f['status']['name']} · {(f.get('priority') or {}).get('name', '-')}")
print(f"'{f['summary']}'")
print(f"assignee: {name(f['assignee'])} | reporter: {name(f['reporter'])}")
print(browse(cfg, a.key))
print("\n--- description ---")
print(text(f.get("description")).strip() or "(empty)")
comments = f["comment"]["comments"][-a.comments:]
if comments:
    print(f"\n--- last {len(comments)} comments ---")
    for c in comments:
        print(f"[{c['created'][:10]}] {name(c['author'])}:")
        print(text(c["body"]).strip() + "\n")
