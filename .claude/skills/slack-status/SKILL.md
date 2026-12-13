---
name: slack-status
description: Post on the team Slack channel a status of what was done in a period (since a date, a sprint, a month) - the tasks and the hotfixes, from the changelog. Use when the user asks for a status / report / "what we worked on" since a date, to announce the work of a period on Slack, or "/slack-status" (in any language). Only when Slack is configured.
---

# slack-status

`python3 .claude/scripts/status.py slack` first; not configured → say so and stop.

## 1. Period

The user gives it ("since 1 September", "this sprint: 1 Sep → 13 Dec"). Not given → ask once:
"From which date? (until today)". Don't guess.

## 2. Collect

```
python3 .claude/scripts/log/summary.py --since 2026-09-01 --until 2026-12-13 --dry-run
```

`--dry-run` only prints: the local monthly summaries are not touched. "Changes" (changelog entries) is the
source; "Work done" only adds what has no entry yet or is still in progress.

## 3. Write

**English**, for the team: what is now available or fixed, not files, not who did it, not how.

- **Tasks** = entries with a Jira key. One line each: key as link (`<JIRA_URL/browse/ENE-12|ENE-12>`, `JIRA_URL`
  from `.env`) + what it gives, in a few words.
- **Hotfixes** = everything without a key: no link, only the title and what it is about (`title - what it fixes or
  gives`), one line each. Many small ones on the same area → one line.
- **In progress** = history folders not done, title only.
- **Server setup** = the "Deploy / setup" lines, if any.
- Long period (many entries): group lines by area with a bold label; still one line per item, no paragraphs.

~~~
*Status - 1 Sep → 13 Dec*

*Tasks*
• <https://example.atlassian.net/browse/ENE-12|ENE-12> Patient import from CSV
• <https://example.atlassian.net/browse/ENE-15|ENE-15> Invoices export to PDF

*Hotfixes*
• Login with uppercase emails - accounts with uppercase letters in the email can log in again
• Unused skills - skills of services a project doesn't use can be deleted once

*In progress*
• Payments retry

*Server setup*
• cron: `*/5 * * * * php artisan imports:cleanup`
~~~

Drop empty sections. Slack mrkdwn only (`*bold*`, `` `code` ``, `<url|label>`). Nothing in the period → say so,
post nothing.

## 4. Show, then post

Show the full message in the console and wait for "ok" (the user may change lines). Then write it to the
scratchpad as `.txt` and:

```
python3 .claude/scripts/slack/post.py --file <status.txt>
```

Final answer = the message link.
