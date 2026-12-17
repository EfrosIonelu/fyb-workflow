---
name: worklog
description: Keep the work history of every prompt and Jira task in .claude/project/history (task, plan, review, questions, tokens) and the pending questions list. Use at the start of any implementation work, when a plan or review is written, when a question for someone else comes up, and when a task is closed (in any language).
---

# worklog

All state of a piece of work lives in its history folder, never only in the conversation. Scripts are in
`.claude/scripts/log/`; templates in `.claude/templates/history/`. Do not create the files by hand.

## Which folder

Every prompt that changes code gets a folder, small or big, with Ponytail or Superpowers. Create it before
the first edit; never skip it to go faster.

First write the user's prompt to a file in the scratchpad, then:

- Work on a Jira ticket → `python3 .claude/scripts/log/history_new.py --jira ENE-3 --prompt-file <file> --title "..."`
  → `history/2026-12-06_ENE-3/` (one folder per ticket, reused across days; the date is the day it started).
- Any other prompt that changes code → `python3 .claude/scripts/log/history_new.py --prompt-file <file> --title "..."`
  → `history/YYYY-MM-DD_<title-slug>/` (`_v1`, `_v2` … when taken).
- Questions, explanations, reading only → no folder.

## The user's prompts

The user adds information in the prompt that is not in the ticket (rules, corrections, choices). It must not be lost:

- **Every** prompt about the task goes into `prompt.md`, with a ticket too: the first one, and each later one that adds
  or changes something (a correction, a new request, an answer to a question). Save it before you start working on it.
- Later prompts: the same `--jira` command, or `--folder <history folder> --prompt-file <file>` without a ticket. It is
  added below with the date and time.
- Word for word, in the user's language, pasted text included. No summary, no translation, no corrected spelling. An
  image stays `[Image #2]` plus a few words about what it shows. Never save passwords, tokens or keys: write `[secret]`.
- Not saved: "ok", "continue", and messages about something else.
- What the prompt changes also goes into `task.md` as a dated line. `prompt.md` is never
  posted (Jira, Slack, PR).

## When to write what

| Moment | File | Rule |
|---|---|---|
| each prompt about the task | `prompt.md` | word for word, see "The user's prompts" |
| start | `task.md` | "What I understood" in 2-5 lines + acceptance criteria, before any code |
| plan ready | `plan.md` | files, steps, tests with priority (P1 first); wait for the user's OK |
| after implementing | `review.md` | written by a **fresh subagent on `model: sonnet`** that gets only `prompt.md`, `task.md`, `plan.md` and the diff, never the conversation; it checks missing requirements as well as extra code; then fill "Triage" yourself. Small tasks: no subagent, a short self-check in `review.md` |
| question for someone else | `log/questions.py add "..." --who "..." --task <folder> [--link <jira/slack url>]` | ask once, with your recommendation |
| answer arrives / not needed | `log/questions.py answer Q-003 "..."` / `log/questions.py ignore Q-003 "reason"` | it moves into `questions_and_responses.md` |
| close | `task.md` "Result" + `python3 .claude/scripts/log/tokens_report.py <folder>` | result = what was done, PR link, what is left |

## Writing rules

- Short. A file you have to scroll is too long: `task.md` and `plan.md` fit on one screen.
- Facts only: file paths, commands, links. No narration of what you tried.
- `plan.md` tests: each P1 test must be seen failing before the fix, and say how it is run.
- Never delete or rewrite an older section; append a dated line instead.
- Pending questions: show them with `python3 .claude/scripts/log/questions.py` when the user asks what is waiting.
