# fyb-workflow

A `.claude/` folder you copy into projects: skills, scripts and templates for working with
Jira, Slack, GitHub and Sentry from Claude Code.

## Quick start

1. Copy `.claude/` and `.mcp.json` into the project.
2. `cp .claude/project/.env.example .claude/project/.env` and fill in the tokens.
3. Restart Claude Code, then `/mcp` → authenticate `atlassian` and `slack`.

## Scripts (no model tokens)

```
python3 .claude/scripts/jira_list.py --open --mine
python3 .claude/scripts/jira_ticket.py ENE-3
python3 .claude/scripts/mr_list.py
python3 .claude/scripts/slack_post.py "message"
python3 .claude/scripts/slack_history.py --days 7
python3 .claude/scripts/sentry_list.py --limit 25
python3 .claude/scripts/sentry_issue.py READI-CORE-1A
python3 .claude/scripts/sentry_ignore.py READI-CORE-1A --reason "..."
python3 .claude/scripts/sentry_resolve.py READI-CORE-1A
python3 .claude/scripts/sentry_slack.py --env sandbox --period 24h --dry-run
```

## Skills

- `fyb-jira`: Jira tickets and comments
- `fyb-slack`: channel announcements (functionality, API, one-time server commands, cron, workers, config)
- `fyb-slack-summary`: summary of the channel, posted back to the channel

Everything posted to Jira / GitHub / Slack is in English. General information only: what a feature does
and how to run it, not who worked on it or what they ran.

Current version: `.claude/VERSION`.
