# neutral example ids

- **Source:** prompt (no Jira ticket)
- **Started:** 2026-12-09
- **Status:** done

## What I understood
Example Sentry IDs in skills, sentry scripts and README carried the client/project name. Replace them with
neutral IDs (APP-STAGING-E4, APP-CORE-1A, app-staging). No other behaviour changes.

## Acceptance criteria
- [x] no client or company name in any tracked file content (grep, history excluded)
- [x] sentry scripts still compile

## Result
Example IDs replaced in 2 skills, 5 sentry scripts and README (usage text only). Branch hotfix/20261209, not pushed.
Left: one old commit message (52645f5) still has the name; only a history rewrite changes it.

## Tokens
tokens: 578k (opus-5-5 578k) · output 3k · cache read 99% · 0 subagents · ~$0.23
