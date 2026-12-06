#!/usr/bin/env python3
"""Plain-text summary of what was done since the last summary, from the changelog entries and the history
folders (no model calls). Saved in project/summaries/YYYY-MM-DD_summary[_vN].md.

usage: log/summary.py                          since the last summary (everything, the first time)
       log/summary.py --since 2026-11-01 [--until 2026-11-30]
       log/summary.py --dry-run                print only, save nothing

The period goes by the date in the names (YYYY-MM-DD_...): the changelog entry's date and the day a history
folder was started. The next summary starts on the last one's end day; the ids of that day already covered
are kept on its last line, so nothing is listed twice.
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import ROOT  # noqa: E402
from common.names import dated, parse  # noqa: E402

PROJECT = ROOT / "project"
SUMMARIES = PROJECT / "summaries"
KINDS = ("frontend", "api", "concept")
MARK = re.compile(r"<!-- covered: until=(\S+) ids=(.*) -->")

p = argparse.ArgumentParser()
p.add_argument("--since", help="YYYY-MM-DD (inclusive)")
p.add_argument("--until", default=date.today().isoformat(), help="YYYY-MM-DD (inclusive), default today")
p.add_argument("--dry-run", action="store_true")
a = p.parse_args()

# ---- period: from the last summary, unless given ----
seen, since = set(), a.since
if not since:
    last = sorted((f for f in SUMMARIES.glob("*.md") if parse(f.stem)), key=lambda f: parse(f.stem)[::2])
    if last:
        m = MARK.search(last[-1].read_text())
        if m:
            since, seen = m.group(1), set(filter(None, m.group(2).split(",")))
since = since or "0000-00-00"


def in_period(day):
    return since <= day <= a.until


def section(md, heading):
    """Text under '## heading' without HTML comments, or ''."""
    m = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    return re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip() if m else ""


# ---- changelog entries ----
changes, deploy, ids = [], [], []
for kind in KINDS:
    for f in sorted((PROJECT / "changelog" / kind).glob("*.json")):
        named, cid = parse(f.stem), f"{kind}/{f.stem}"
        if not named or not in_period(named[0]) or cid in seen:
            continue
        e = json.loads(f.read_text())
        ids.append(cid)
        key = e.get("jira") or ""
        changes.append(f"- [{kind}] {named[0]} {key + ' ' if key else ''}{e.get('title', '')}"
                       + (f": {e['summary']}" if e.get("summary") else ""))
        for s in e.get("sections") or []:
            if "deploy" not in s.get("heading", "").lower():
                continue
            for b in s.get("blocks") or []:
                text = b.get("code") or b.get("text") or "\n".join(map(str, b.get("items") or []))
                lines = [x for x in str(text).splitlines() if x.strip() and not x.startswith("# one-time")]
                if lines:
                    deploy.append(f"- {key or e.get('title', '')}:\n" + "\n".join(f"    {x}" for x in lines))

# ---- history folders ----
work = []
for f in sorted((PROJECT / "history").glob("*")):
    named, hid = parse(f.name), f"history/{f.name}"
    if not f.is_dir() or not named or not in_period(named[0]) or hid in seen:
        continue
    md = (f / "task.md").read_text() if (f / "task.md").exists() else ""
    title = (re.search(r"^# (.+)$", md, re.M) or [None, f.name])[1]
    status = (re.search(r"\*\*Status:\*\*\s*(.+)", md) or [None, "?"])[1].strip()
    result = " ".join(section(md, "Result").split())
    ids.append(hid)
    work.append(f"- {named[0]} {title} ({status})" + (f": {result}" if result else ""))

# ---- open questions ----
pending = PROJECT / "questions" / "pending.json"
questions = [f"- {q['id']} {q['who']}: {q['question']}" for q in
             (json.loads(pending.read_text()) if pending.exists() else [])]

period = f"{since} → {a.until}" if since != "0000-00-00" else f"until {a.until}"
out = [f"# Summary {period}", ""]
for heading, items in (("Changes", changes), ("Work done", work), ("Deploy / setup", deploy),
                       ("Open questions", questions)):
    if items:
        out += [f"## {heading}", *items, ""]
if not (changes or work):
    out += ["Nothing new in this period.", ""]
# the next summary starts on `until`: remember what of that day is already in (this run or an earlier one)
last_day = sorted(i for i in seen | set(ids) if (parse(i.split("/")[-1]) or ("",))[0] == a.until)
out.append(f"<!-- covered: until={a.until} ids={','.join(last_day)} -->")
text = "\n".join(out) + "\n"

print(text)
if a.dry_run or not (changes or work):  # an empty summary is not saved: the next one starts from the same point
    sys.exit(0)
SUMMARIES.mkdir(parents=True, exist_ok=True)
path = dated(SUMMARIES, "summary", ".md", a.until)
path.write_text(text)
print(f"✓ saved {path.relative_to(ROOT.parent)}")
