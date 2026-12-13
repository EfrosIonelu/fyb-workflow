# slack status report for a period

- **Source:** prompt (no Jira ticket)
- **Started:** 2026-12-13
- **Status:** done

## What I understood
The channel-discussion summary (`slack-summary`) is not needed. In its place: `slack-status`, a status of what was
done in a period the user gives (not tied to sprints): tasks (Jira key) and hotfixes (no key) from the changelog,
shown in the console, posted on Slack after "ok". The monthly local summary (`log/summary.py`) stays; Claude
condenses the saved file because the raw one gets too long. Not included: auto-posting, sprint dates from Jira.

## Acceptance criteria
- [x] `slack-summary` and `slack/history.py` removed; `slack-status` skill: period → collect → tasks/hotfixes → show → ok → post
- [x] references updated: `status.py` skill groups, `CLAUDE.md` (no more posting exception), README, `.env.example` scopes
- [x] `changelog` skill: monthly summary is condensed by Claude, `covered` line kept

## Result
`slack-status` replaces `slack-summary`; collection reuses `log/summary.py --dry-run`, posting reuses `slack/post.py`.
Removed the channel reader (`slack/history.py`, `channel_id`), Slack bot needs only `chat:write`. Committed on master.
2026-12-13: hotfix line = title + what it is about, no link (user).

## Tokens
tokens: 603k (opus-5-5 603k) · output 5k · cache read 99% · 0 subagents · ~$0.27
