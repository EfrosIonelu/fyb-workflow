---
name: sentry-slack
description: Post the latest Sentry errors to the team Slack channel as a readable card - short summary, each error with level, a short intro (route or command it fails on, how often, when last), a one-line explanation and a link to Sentry. Use when the user wants Sentry errors on Slack ("pune erorile pe slack", "trimite un rezumat cu erorile din sentry") (in any language). Only when Sentry and Slack are configured.
---

# sentry-slack

Script: `python3 .claude/scripts/sentry/to_slack.py`. Uses the Sentry config and the Slack config
(`SLACK_BOT_TOKEN`, `SLACK_CHANNEL`) from `.claude/project/.env`. Locally ignored issues are skipped.
`python3 .claude/scripts/status.py` first: both `sentry` and `slack` must be ok, otherwise say which one is missing and stop.

```
python3 .claude/scripts/sentry/list.py --env sandbox --period 24h          # see what will go in
python3 .claude/scripts/sentry/to_slack.py --env sandbox --period 24h --notes <notes.json> --dry-run
python3 .claude/scripts/sentry/to_slack.py --env sandbox --period 24h --notes <notes.json> [--only E4 E5] [--thread <ts>]
```

## Flow

1. **Scope.** Environment and period from the conversation; otherwise suggest `--period 24h` and the
   environment the user works on. Max 10 errors by default (`--limit`, hard cap 20).
2. **Read each error** with `sentry/issue.py` and look at the failing line in the code, so the explanation
   is the cause, not the exception text repeated.
3. **Write `notes.json` in the scratchpad**, English:
   ```json
   {"summary": "2 new errors on sandbox in the weather API. Both return 500 to the caller.",
    "issues": {"READI-STAGING-E4": "Forecast loop reads one day past the end of the list. Fails on every call.",
               "READI-STAGING-E5": "`c` is not validated; non-numeric input crashes instead of returning 400."}}
   ```
   - `summary`: 1-2 sentences. What's new, what's the impact, what's most urgent. Slack mrkdwn allowed.
   - per issue: one sentence, a mini intro in plain words: what fails, the cause, the impact. The route /
     command, how often and when last are added by the script, don't repeat them. If a fix is already in a PR / ticket, add the link
     `<url|ENE-12>`.
4. **Dry run**, then show the user the preview as it will look (header, summary, each card). Wait for "ok".
5. Post. Final answer = the script's two lines (channel + link).

## What the card looks like

```
Sentry: 2 open errors · readi-staging · sandbox · last 24h
12 events · 3 users affected · Open in Sentry
<summary>
──────────
🔴 READI-STAGING-E4  IndexError: list index out of range         [View]
   Route `GET /forecast` · 12 events in 2d (~6/day) · last 5m ago · 3 users
   Forecast loop reads one day past the end of the list.

🔴 READI-STAGING-E7  RuntimeError: lock timeout                    [View]
   Command `app:sync-patients` · once · last 1h ago
   Nightly sync waits on a lock held by the import worker.
```

## Rules

- English on Slack. No who-did-what, no local debugging story. Same tone as the `slack` skill: short, concrete.
- No secrets, tokens or personal data from the event (emails, request bodies) in the notes.
- Before posting to a channel the user didn't name, check it's `SLACK_CHANNEL` and say which channel it is.
