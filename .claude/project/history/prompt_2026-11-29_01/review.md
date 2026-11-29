# Review — Single close message, commit format, MCP opt-in

- **Reviewer:** fresh subagent (saw only task.md, plan.md and the diff)
- **Date:** 2026-11-29

## Major risks
- task-flow "How to ask" still asked one by one at the close → scoped to outside the close.
- jira flow re-asked 3-4 questions during the close → takes them from the close line.

## Minor
- close example had no commit line; Case 1 "(ask)"; slack MCP needed "if enabled"; commit on base branch; `.mcp.json` commit vs ignore not said; atlassian URL v1 → v2.

## OK / checked
- acceptance criteria 1-3 met; no other root `.mcp.json` references; no private names.

## Triage
- both majors: fixed.
- commit line, Case 1, slack MCP, base branch commit: fixed.
- "base is main": not a problem, status.py says PRs go into master.
- `.mcp.json` commit/ignore: left to the team, said in the result.
- atlassian v2: kept (v1 removed 2027-03-01).

## 2026-11-29 · deploy_facts.py (sonnet subagent)
- Major, fixed: diff prefixes from user git config, quoted / spaced paths, non-UTF-8 crash, Laravel cron forms (`dailyAt`, `twiceDaily`, …).
- Minor, fixed: rules limited to code/config files, `tests/ vendor/ docs/ .claude/` skipped, secrets masked in cron lines, untracked files over 500 KB skipped.
- Minor, not fixed: multi-line attributes, Symfony YAML routes, `env()` in config files, messenger routing. The model fills these in from the code.
