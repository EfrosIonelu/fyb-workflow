---
name: fyb-sentry-fix
description: Show the open Sentry errors and fix them one by one - explain the cause in the code, propose a fix, apply it after confirmation, verify, then mark the issue resolved in Sentry. Use when the user wants to see / fix Sentry errors ("arata-mi erorile", "hai sa reparam erorile", "fix READI-STAGING-E4") or pastes a Sentry link to fix (in any language).
---

# fyb-sentry-fix

Scripts in `.claude/scripts/` (config in `.claude/project/.env`). Run them from `.claude/scripts/`.
Listing, single-issue lookup and ignoring are the same as in `fyb-sentry`.

| Step | Command |
|---|---|
| list | `python3 sentry_list.py [--env sandbox] [--period 24h] [--limit 25]` |
| details | `python3 sentry_issue.py <SHORT-ID \| id \| URL>` |
| resolved | `python3 sentry_resolve.py <ref> [--next-release]` |
| not a bug | `python3 sentry_ignore.py <ref> --reason "..."` |

## 1. Show the errors

Run `sentry_list.py` (ask for an environment only if the project mixes several and the user didn't say).
Show a numbered table, in the user's language:

| # | Error | Where | Events | Last seen |
|---|---|---|---|---|
| 1 | `IndexError: list index out of range` | `/forecast` | 1 | 5m ago |

Under the table, one line per error with your first guess of severity (crash for all users / bad input /
noise). Ask which one to start with; suggest the most frequent or the newest crash.

## 2. Per error: understand

1. `sentry_issue.py <ref>`: exception, in-app frames, request, tags.
2. Map frame paths to the repo (`/app/src/...`, `/var/www/...` → path in the working directory) and **read the
   code around the failing line**, plus the caller if needed.
3. Reproduce when it is cheap (the request is in the event: method, URL, query). Don't hit production.
4. Tell the user, short:
   - **What fails**: the exception in plain words.
   - **Why**: the real cause in the code (`file:line`), not the symptom.
   - **Who is affected**: count / users / environment from the event.
   - **Fix**: the change you propose, as a small diff. Mention the right HTTP status if it's a bad-input case
     (400, not 500). If it is not a code bug (bot traffic, expected input), propose ignoring instead.

## 3. Fix

Only after the user says ok: apply the diff. Keep it minimal, same style as the file. Then verify:
re-run the request from the event (or a unit test if the project has tests for that code) and show the
before / after response.

## 4. Close in Sentry

Ask: resolve now, resolve in next release (`--next-release`, good when the fix still needs a deploy), or
leave open. Run `sentry_resolve.py` accordingly. Then go to the next error, or stop if the user says so.

If the user wants a ticket instead of / besides the fix, hand over to `fyb-jira` (Bug sections + Sentry link).
If they want the team to know, hand over to `fyb-sentry-slack`.

## Rules

- Never change code before the user agrees to the proposed fix.
- Never resolve or archive in Sentry without asking: it changes the issue for the whole team.
- One error at a time. At the end, a short recap: fixed / ignored / left open, with links.
