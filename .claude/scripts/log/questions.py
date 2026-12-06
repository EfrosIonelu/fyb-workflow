#!/usr/bin/env python3
"""Questions waiting on someone else. Only pending ones are kept; answered / ignored ones move into the
history folder of their task (questions_and_responses.md) and leave pending.json.

usage: log/questions.py                                        list pending (with links)
       log/questions.py add "question" --who "Name (role)" --task 2026-12-06_ENE-3 [--link URL]
       log/questions.py answer Q-003 "the answer"
       log/questions.py ignore Q-003 "reason"
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import ROOT  # noqa: E402

PENDING = ROOT / "project" / "questions" / "pending.json"
HISTORY = ROOT / "project" / "history"


def load():
    return json.loads(PENDING.read_text()) if PENDING.exists() else []


def save(items):
    PENDING.parent.mkdir(parents=True, exist_ok=True)
    PENDING.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n")


def next_id(items):
    used = [int(q["id"][2:]) for q in items]
    for folder in HISTORY.glob("*/questions_and_responses.md"):
        used += [int(line.split("Q-")[1][:3]) for line in folder.read_text().splitlines()
                 if line.startswith("### Q-") and line[6:9].isdigit()]
    return f"Q-{max(used, default=0) + 1:03d}"


def close(qid, label, text):
    items = load()
    q = next((x for x in items if x["id"] == qid.upper()), None)
    if not q:
        sys.exit(f"{qid} is not pending")
    target = HISTORY / q["task"] / "questions_and_responses.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a") as f:
        f.write(f"\n### {q['id']} · {q['asked']} → {date.today()}\n"
                f"- **Question:** {q['question']}\n- **Asked to:** {q['who']}\n"
                f"- **Link:** {q.get('link') or '-'}\n- **{label}:** {text}\n")
    save([x for x in items if x["id"] != q["id"]])
    print(f"✓ {q['id']} {label.lower()} → {target.relative_to(ROOT.parent)}")


p = argparse.ArgumentParser()
sub = p.add_subparsers(dest="cmd")
s = sub.add_parser("add")
s.add_argument("question")
s.add_argument("--who", required=True)
s.add_argument("--task", required=True, help="history folder name, e.g. 2026-12-06_ENE-3")
s.add_argument("--link", default="")
for name in ("answer", "ignore"):
    s = sub.add_parser(name)
    s.add_argument("id")
    s.add_argument("text")
a = p.parse_args()

if a.cmd == "add":
    items = load()
    q = {"id": next_id(items), "question": a.question, "who": a.who, "task": a.task,
         "link": a.link, "asked": str(date.today())}
    save(items + [q])
    print(f"✓ {q['id']} added (waiting on {a.who})")
elif a.cmd == "answer":
    close(a.id, "Answer", a.text)
elif a.cmd == "ignore":
    close(a.id, "Ignored", a.text)
else:
    items = load()
    if not items:
        print("No pending questions.")
    for q in items:
        days = (date.today() - date.fromisoformat(q["asked"])).days
        print(f"{q['id']}  {days:>3}d  {q['who'][:20]:<20} {q['task'][:22]:<22} {q['question'][:70]}")
        if q.get("link"):
            print(f"      {q['link']}")
