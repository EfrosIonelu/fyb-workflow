#!/usr/bin/env python3
"""Token usage of the work done for one history folder, from the Claude Code transcripts (no model calls).

usage: log/tokens_report.py <history folder>            writes <folder>/tokens.json and the "## Tokens" section of task.md
       log/tokens_report.py <history folder> --dry-run  prints only

Counts the main session (CLAUDE_CODE_SESSION_ID, or the one saved in .meta.json) and all its subagents,
from .meta.json started_at until now. Streamed entries are de-duplicated by message id.
Cost is computed only if config.json has "token_prices": {"<model>": {"input": $, "output": $,
"cache_read": $, "cache_write": $}} in USD per million tokens; otherwise it is left out (never guessed).
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.env import ROOT  # noqa: E402

FIELDS = {"input": "input_tokens", "output": "output_tokens",
          "cache_read": "cache_read_input_tokens", "cache_write": "cache_creation_input_tokens"}

p = argparse.ArgumentParser()
p.add_argument("folder")
p.add_argument("--dry-run", action="store_true")
a = p.parse_args()

folder = Path(a.folder).resolve()
meta = json.loads((folder / ".meta.json").read_text()) if (folder / ".meta.json").exists() else {}
session = os.environ.get("CLAUDE_CODE_SESSION_ID") or meta.get("session_id")
if not session:
    sys.exit("No session id (CLAUDE_CODE_SESSION_ID or .meta.json session_id)")
since = datetime.fromisoformat(meta["started_at"]) if meta.get("started_at") else None

project_dir = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT.parent))
main_log = project_dir / f"{session}.jsonl"
if not main_log.exists():
    sys.exit(f"Transcript not found: {main_log}")
logs = [("main", main_log)] + [("subagent", f) for f in sorted((project_dir / session / "subagents").glob("*.jsonl"))]

per_model = defaultdict(lambda: defaultdict(int))
seen, subagents = set(), set()
for kind, log in logs:
    for line in log.open():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") != "assistant":
            continue
        ts = d.get("timestamp")
        if since and ts and datetime.fromisoformat(ts.replace("Z", "+00:00")) < since:
            continue
        m = d.get("message", {})
        mid, usage = m.get("id"), m.get("usage")
        if not usage or mid in seen:
            continue
        seen.add(mid)
        if kind == "subagent":
            subagents.add(log.stem)
        for name, field in FIELDS.items():
            per_model[m.get("model", "unknown")][name] += usage.get(field) or 0

prices = {}
cfg = ROOT / "project" / "config.json"
if cfg.exists():
    prices = json.loads(cfg.read_text()).get("token_prices", {})

total = defaultdict(int)
cost = 0.0 if prices else None
for model, u in per_model.items():
    for k, v in u.items():
        total[k] += v
    if prices and model in prices:
        cost += sum(u[k] * prices[model].get(k, 0) for k in FIELDS) / 1e6
all_in = total["input"] + total["cache_read"] + total["cache_write"]
cache_pct = round(100 * total["cache_read"] / all_in) if all_in else 0


def short(n):
    return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{n / 1e3:.0f}k"


models = ", ".join(f"{m.replace('claude-', '')} {short(sum(u.values()))}" for m, u in per_model.items())
line = (f"tokens: {short(sum(total.values()))} ({models}) · output {short(total['output'])} · "
        f"cache read {cache_pct}% · {len(subagents)} subagents" + (f" · ~${cost:.2f}" if cost is not None else ""))

report = {"generated_at": datetime.now(timezone.utc).isoformat(), "session_id": session,
          "since": meta.get("started_at"), "subagents": len(subagents), "total": dict(total),
          "per_model": {m: dict(u) for m, u in per_model.items()}, "cost_usd": cost, "summary": line}
print(line)
if a.dry_run:
    sys.exit(0)

(folder / "tokens.json").write_text(json.dumps(report, indent=2) + "\n")
task = folder / "task.md"
if task.exists():
    text = task.read_text()
    section = f"## Tokens\n{line}\n"
    text = re.sub(r"## Tokens\n(?:.*\n?)*?(?=\n## |\Z)", section, text) if "## Tokens" in text else text + "\n" + section
    task.write_text(text)
