---
name: slack
description: Write and post a Slack message to the team channel about a feature, API or release - what it does and what must be set up on the server (one-time commands, cron jobs, workers, env vars). Use when the user asks to write / announce / post something on Slack, or wants to share a change with the team - a finished ticket, a hand-over to a teammate, a release (in any language). Only when Slack is configured in .claude/project/.env.
---

# slack

**First:** `python3 .claude/scripts/status.py slack`. Not configured → say so in one line and stop.

Post with `python3 .claude/scripts/slack/post.py --file <message.txt> [--thread <ts>]`.
Use the Slack MCP only if it is enabled, and only for things the script can't do (never as a replacement for a
missing token).

When to post at all (case 1 / 2 / 3): see `task-flow`. Nothing to report → no message.

## Language

**Always English** in Slack, Jira and GitHub comments, whatever language the conversation is in.
Talk to the user in their language; only the posted text is English.

## What goes in (general information)

The reader wants to know **what exists now and how to run it**, not the story of how it was built.

Include, when relevant:
- **What it does** - the functionality, in 1-3 sentences, from the user's / caller's point of view.
- **API** - method + path, auth, main params, a short example request/response, error codes that matter.
- **One-time on the server** - commands to run once per deploy/env: migrations, seeders, data backfills,
  cache clear, index rebuild, new storage links, etc.
- **Cron** - the exact crontab line(s) or scheduler entry, how often, and what each one does.
- **Workers** - queue name, the command to run (e.g. `php artisan queue:work --queue=emails`,
  `php bin/console messenger:consume async`), how many processes, supervisor/systemd notes.
- **Config** - new env vars / config keys, with an example value (never a real secret).
- **Links** - Jira ticket, PR, docs. One line.

Leave out:
- Who worked on it, where, which files or classes were touched, what was done today.
- Commands that were run locally, test runs, debugging history, "I fixed / I changed".
- Anything the reader doesn't need to use or deploy the feature.

If a section has nothing in it, drop the section. Don't write "Cron: none".

## Where to find the facts

Start with `python3 .claude/scripts/git/deploy_facts.py`: it lists migrations, cron, workers, commands, env keys, routes and
dependency changes from the branch diff, without the model. Run it once per close and reuse the output for
the Slack, Jira, PR and changelog drafts. Then read the code only for what it can't know (what a route returns,
how many worker processes, what a cron does). On other stacks it finds less; check the diff for:
- new routes / controllers → API section
- migrations, seeders, one-off commands → one-time section
- scheduler (`routes/console.php`, `app/Console/Kernel.php`, `#[AsCronTask]`, `crontab`) → cron section
- queued jobs / listeners / message handlers (`ShouldQueue`, `#[AsMessageHandler]`, queue names) → workers section
- new keys in `.env.example` / config files → config section

If a fact can't be found in the code, ask the user one short question. Never invent a command.

## Flow

1. Gather the facts above from the conversation, code and ticket (`jira/ticket.py` if a key is mentioned and
   Jira is configured: take the status and the last comment from it).
2. Write the draft to the scratchpad as `.txt`, **show it in full**, wait for "ok" / corrections.
3. Only after explicit confirmation run `slack/post.py`. Final answer = the script's two lines.

## Format (Slack mrkdwn, not markdown)

`*bold*`, `_italic_`, `` `code` ``, ```` ``` ```` blocks, `<url|label>`, `•` or `-` bullets. No `#` headings, no `**`.

~~~
*Patient import API* - partners can now upload patients as CSV and get a validation report back.

*API*
• `POST /api/v1/patients/import` - multipart `file` (CSV, max 10 MB), Bearer token
• returns `202` with `{ "import_id": "..." }`; poll `GET /api/v1/patients/import/{id}`

*One-time on the server*
```php artisan migrate --force```

*Cron*
```*/5 * * * * php /var/www/app/artisan imports:cleanup```
Removes import files older than 24h.

*Workers*
• queue `imports`: `php artisan queue:work --queue=imports --tries=3`, 2 processes (supervisor)

*Config*
• `IMPORT_MAX_ROWS=50000`

<https://your-company.atlassian.net/browse/ENE-12|ENE-12>
~~~

## Task messages

**Done (case 1)**: one line is enough.
~~~
*ENE-12 Patient import API* is done · status: In review · <pr-url|PR #42> · <ticket-url|ENE-12>
~~~

**Hand-over (case 2)**: what the other person needs, not a dry "done".
~~~
@ana *ENE-12 Patient import*: API part done, frontend can start.
• `POST /api/v1/patients/import` - multipart `file`, returns `202 {import_id}`
• `GET /api/v1/patients/import/{id}` - `status`: queued / running / done / failed, `errors[]`
• The last comment (pagination on errors) is done: `?page=2&per_page=50`
Try it on sandbox: `https://sandbox.example.com/api/v1/...`
Status: In progress (frontend left) · <pr-url|PR #42> · <ticket-url|ENE-12>
~~~

## How to write (human, not AI)

- Short sentences. One idea per sentence. No emojis, no "robust / seamless / comprehensive".
- Lead with what the thing does. No "This message is to inform…".
- Concrete names, paths, numbers. If something is unknown, say "not decided yet".
- Commands go in code blocks exactly as they must be typed on the server.
