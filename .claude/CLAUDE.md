# Team workflow

- Start of any code work: follow the `task-flow` skill (ticket or not, branch, what will be reported).
- `python3 .claude/scripts/status.py` shows which services are configured. A service that is not configured
  is skipped completely: no skill for it, no questions about it, no MCP replacement.
- Nothing goes to Jira, Slack or GitHub without showing the full text first and getting an "ok"
  (the only exception: the channel summary in `slack-summary`).
- Post only what helps someone else. No ticket for a small fix, no Slack message when there is nothing to report.
- Everything posted is in English; talk to the user in their language.
- One task = one branch (`feature/ENE_1`, `hotfix/YYYYMMDD`, `_v1`, `_v2` when taken), PRs into the base branch
  (`GIT_BASE_BRANCH`, default `master`).
- Never write a company name, client name or person's private details into commits, PRs, tickets, Slack
  messages or these files, unless the user writes it in the text to post.
