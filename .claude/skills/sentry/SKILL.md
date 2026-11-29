---
name: sentry
description: Work with Sentry errors of the project - list the latest errors, open one error the user gives (short id, id or Sentry link) and find the cause in the code, ignore errors. Use when the user mentions Sentry, "ultimele erori", "uita-te la eroarea asta", pastes a sentry.io link, or wants to ignore an error (in any language). Only when Sentry is configured.
---

# sentry

Scripts in `.claude/scripts/sentry/` (token in `.claude/project/.env`, org/project in `.env` or
`.claude/project/config.json`). `python3 .claude/scripts/status.py sentry` first; not configured → say so and stop.

| Need | Command |
|---|---|
| latest errors | `python3 .claude/scripts/sentry/list.py [--limit 25] [--period 14d] [--env sandbox] [--query "level:error"]` |
| one error | `python3 .claude/scripts/sentry/issue.py <SHORT-ID \| id \| URL> [--full]` |
| ignore (local only) | `python3 .claude/scripts/sentry/ignore.py <ref> --reason "..."` or `--match "text in title"` |
| ignore in Sentry too | `python3 .claude/scripts/sentry/ignore.py <ref> --in-sentry --reason "..."` |
| ignored list / undo | `python3 .claude/scripts/sentry/ignore.py --list` · `--remove <ref or match text>` |

## Flows

**List.** Run `sentry/list.py` and show the result as a short table: short id, title, how often, last seen.
Locally ignored issues are hidden (the script says how many). Don't analyse each one unless asked.

**One error.** Run `sentry/issue.py`. Its third line is the intro: route or command it fails on, how often,
when last, users. Start your answer with that line. To actually fix errors, follow `sentry-fix`; to post
them on Slack, `sentry-slack`. Then open the in-app frames in the codebase (the paths are from the
server, e.g. `/app/src/...` → `src/...`) and explain in 3-5 lines: what fails, why, where. Propose a fix,
don't apply it until the user says so. If the user wants a ticket, hand over to `jira` (Bug sections,
with the Sentry link).

**Ignore.** Default is local: the issue stays in Sentry for everyone, we only skip it in our lists.
Always ask for a short reason. Use `--in-sentry` only when the user explicitly wants it archived in Sentry
(it changes the issue for the whole team). Use `--match` when the user means a family of errors
("ignore all the Connection refused").

## Notes

- `sentry_ignore.json` lives next to `.env` and is per project; it can be committed so the team shares it.
- API base defaults to `https://<org>.sentry.io` (works for US and EU orgs); override with `SENTRY_URL`.
- Anything posted from here to Jira / Slack is in English; talk to the user in their language.
