# Single close message, commit format, MCP opt-in

- **Source:** prompt (no Jira ticket)
- **Started:** 2026-11-29
- **Status:** in progress

## What I understood
- All end-of-task questions (PR, Jira, Slack, PR on Slack, changelog) become one close message with suggestions.
- Commit message format: `ENE-12:` (key from the branch) then `- fix: ...` / `- feature: ...` lines.
- Atlassian/Slack MCP off by default: `.mcp.json` becomes an optional template.
- Not included: worklog tiers, base branch detection, hotfix slug, deploy_facts.py (explained only).

- 2026-11-29: added scope: subagents on smaller models (CLAUDE.md, worklog review on sonnet); `git/deploy_facts.py` used by slack / jira / git-pr / changelog.

## Acceptance criteria
- [ ] task-flow step 3 describes one close message; git-pr / changelog point to it instead of asking separately
- [ ] git-pr has the commit format with an example
- [ ] no `.mcp.json` at the root; README explains how to turn MCP on

## Result
<!-- Filled at close: what was done, PR link, what is left. -->

## Tokens
<!-- Filled by tokens_report.py -->
