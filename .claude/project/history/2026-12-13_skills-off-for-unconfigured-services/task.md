# skills off for unconfigured services

- **Source:** prompt (no Jira ticket)
- **Started:** 2026-12-13
- **Status:** done

## What I understood
Skills of services not configured in `.env` are noise (their descriptions load every session, they can fire by
mistake). `status.py` lists them; after the user's one "ok" they are deleted and the choice is saved in
`config.json` (`workflow.skills_off`, `source`, `version`), so a new archive copy can be cleaned again.
Restoring = one generic line in `CLAUDE.md` (fetch the folder from `workflow.source` at `workflow.version`).
Not included: a restore script, branch (user: work on master).

## Acceptance criteria
- [x] `status.py` shows unused skills: jira; slack, slack-summary; sentry, sentry-fix; sentry-slack (needs both);
      git-pr only when GitHub is not configured and `gh` is missing
- [x] `status.py --skills off` deletes them and records `skills_off` + `version`; `--skills keep` stops the question
- [x] skills listed in `skills_off` that come back with a new archive are shown again as unused
- [x] `CLAUDE.md` line on how to restore; README section; `config.json` has `workflow.source`

## Result
`status.py` lists/deletes/keeps unused skills (`--skills off|keep`), `config.json` → `workflow`, rule in `CLAUDE.md`,
`task-flow`, README, concept changelog entry. Committed on master (user's choice, no branch, no PR).
Left: tag releases (`v0.4.0`) so restoring a skill at a version is one command.

## Tokens
tokens: 777k (opus-5-5 777k) · output 9k · cache read 98% · 0 subagents · ~$0.46
