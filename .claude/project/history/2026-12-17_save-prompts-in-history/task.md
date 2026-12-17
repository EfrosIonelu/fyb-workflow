# Save prompts in history

- **Source:** prompt (no Jira ticket)
- **Started:** 2026-12-17
- **Status:** done

## What I understood
`history_new.py` saved the prompt only for work without a ticket. With a ticket, what the user adds in the prompt
(rules, corrections, choices) was lost. Now every prompt about the task is kept word for word, also the later ones.

## Acceptance criteria
- [x] `--prompt-file` is required, with `--jira` too; `prompt.md` is in every history folder
- [x] a later prompt is added below with the date and time (`--jira` again, or `--folder <name>`), not twice when run again
- [x] an empty prompt file or an unknown folder gives an error
- [x] rule in `worklog`, `task-flow`, `CLAUDE.md`; the review subagent reads `prompt.md` too

## Result
Done on `hotfix/20261217`. Other projects get it by copying `scripts/log/history_new.py`, `skills/worklog`,
`skills/task-flow`, `templates/history/review.md` and `CLAUDE.md`. Old history folders of tickets have no `prompt.md`:
it is created at their next prompt.
