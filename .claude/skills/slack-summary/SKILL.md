---
name: slack-summary
description: Summarize everything in the team Slack channel (since the last summary, or a given period) and post the summary back to the same channel. Use when the user asks for a Slack / channel summary, what was discussed on Slack, or "/slack-summary" (in any language). Only when Slack is configured.
---

# slack-summary

`python3 .claude/scripts/status.py slack` first; not configured → say so and stop.

## 1. Read the channel

```
python3 .claude/scripts/slack/history.py              # since the last "*Channel summary" post (default)
python3 .claude/scripts/slack/history.py --days 7
python3 .claude/scripts/slack/history.py --since 2026-11-01 --until 2026-11-28
```

If the user named a period, use it. Otherwise use the default and say which period it covers.
If the script fails on scopes / membership and the Slack MCP is enabled, fall back to `slack_read_channel` +
`slack_read_thread`. Otherwise tell the user which scope or membership is missing.

## 2. Write the summary

**Always English.** Same content rules as the `slack` skill: general information, not who did what.

Keep:
- Features / APIs that are now available, in one line each, with the ticket or PR link if one was posted.
- Decisions that were made (and the reason in a few words).
- Everything to set up on servers: one-time commands, cron entries, workers, new env vars - collected in one place.
- Open questions and things blocked, with the person who has to answer (`@name`).
- Incidents / outages: what broke, current status.

Drop: greetings, "thanks", status chatter, who worked where, back-and-forth that ended in a decision
(keep only the decision), duplicated links, bot noise. Don't quote messages.

If nothing important happened, say so in one line instead of padding.

## 3. Format

The first line **must** start with `*Channel summary` - `slack/history.py` uses it to find where the next summary starts.

~~~
*Channel summary - 21 Nov → 28 Nov*

*Available now*
• Patient import API - `POST /api/v1/patients/import` (<link|ENE-12>)

*Decisions*
• Imports are capped at 50k rows; bigger files are split by the partner.

*Server setup*
• cron: ```*/5 * * * * php artisan imports:cleanup```
• worker: queue `imports`, 2 processes
• env: `IMPORT_MAX_ROWS`

*Open*
• @ana - which partners get access in the first release?
~~~

Drop empty sections. Slack mrkdwn only (`*bold*`, `` `code` ``, `<url|label>`).

## 4. Post

Write it to the scratchpad as `.txt` and post it **directly** - do not show it first and do not wait for confirmation
(the user asked for this explicitly):

```
python3 .claude/scripts/slack/post.py --file <summary.txt>
```

Final answer = the script's two lines.
