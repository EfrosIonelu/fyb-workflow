---
name: jira
description: Create a Jira ticket or write a Jira comment in a human, clear way - new tickets, bug reports, "fixed" comments, hand-over comments for a teammate. Use when the user asks to create a ticket, write in Jira, comment on ENE-…, or see / list tickets (in any language). Only when Jira is configured in .claude/project/.env.
---

# jira

**First:** `python3 .claude/scripts/status.py jira`. If it says not configured, stop. Tell the user in one line
that Jira is not set up and do nothing else. Don't use the Atlassian MCP instead.

| Need | Command |
|---|---|
| list | `python3 .claude/scripts/jira/list.py [--mine] [--open] [--jql "..."]` |
| read one | `python3 .claude/scripts/jira/ticket.py ENE-3` |
| create | `python3 .claude/scripts/jira/create.py --type Task --summary "..." --body-file <file.md> [--parent ENE-1]` |
| comment | `python3 .claude/scripts/jira/comment.py ENE-3 --body-file <file.md>` |

When to write at all (bug found, fix done, hand-over): see `task-flow`. A small fix needs no ticket.

## Flow: ticket or comment

At task close (the `task-flow` close message): take the audience and content from that line and the
conversation, don't ask, write the draft directly. Otherwise ask **one question per message**, short, each with a suggested answer the user can accept with "yes".
Skip a question when the conversation already answers it.

1. **Who is it for?** dev / QA / PM / client. This sets the tone and the level of detail.
2. **What is it about?** One sentence. For a comment: read the ticket first with `jira/ticket.py`.
3. **What should it contain?** Suggest the default sections for the audience (below); the user adds or removes.
4. **(ticket only) Type?** Task / Story / Bug / Epic. Suggest one.

Then write the draft to the scratchpad as markdown, **show it in full**, and wait for "ok" / corrections.
Only after explicit confirmation run the script. Final answer = the script's two lines (key + link), nothing more.

## Defaults

- Project: `JIRA_PROJECT` from `.env`. Never another project.
- Assignee: the token owner (script does it). The user reassigns from the link.
- No sprint, labels, priority, components unless asked.
- Language: **always English** in Jira (and GitHub / Slack). Talk to the user in their language; only the
  posted text is English. Code, endpoints, field names stay as they are.

## Sections per audience

- **dev:** Context (2-3 lines) · What needs to be done · Acceptance criteria · Technical notes
- **QA:** What changed · Test steps (numbered) · Expected result · Not covered
- **PM / client:** Problem it solves · What changes for the user · Still to decide
- **Bug:** What happens · What should happen · Steps to reproduce · Where (env, route / command, Sentry link)

When the change needs setup (`python3 .claude/scripts/git/deploy_facts.py` lists it), add a **Deploy / setup** section: one-time commands on the server, cron entries,
workers (queue + command + processes), new env vars. Same rules as the `slack` skill.

## Comment types

- **Problem found:** what fails, where (route / command / screen), impact, how to reproduce. 3-6 lines.
- **Fixed:** posted on the same ticket as the problem. What was wrong, what works now, PR link. 2-4 lines.
- **Hand-over (someone continues):** what is ready (routes with method + params + response, commands, events),
  what the other person has to do, how to try it, status, and whether the last comment's request is done.
- **Done:** one or two lines + PR link. Only when the ticket's owner or watchers need it.

## What to write

Facts about the product, written for the reader:
- what the feature or fix does now, from the user's / caller's side;
- the API: method, path, params, response, error codes;
- how to run, configure or deploy it (commands, cron, workers, env vars);
- the status: what is done, what is still open, what the reader has to do.

## What to leave out

The story of the work. The reader doesn't need it:
- who did it, on which machine, in which session;
- which files or classes were touched (that's in the PR);
- what was run locally, tests that were tried, debugging steps;
- first-person narration ("I changed…", "I tried…"). Write "Fixed: …", "`GET /users` now returns…".

## How to write (human, not AI)

- Short sentences. One idea per sentence. Write like a colleague, not like a report.
- Start with what the reader needs; no "The purpose of this ticket is…".
- No filler words, no emojis, no bold everywhere, no "robust / seamless / comprehensive".
- Concrete: names of screens, endpoints, fields, numbers. If something is unknown, say "not known yet".
- A comment answers what was asked; open questions go in a final "Questions" list, each addressed to a person.
- Supported markdown: `#` headings, `-` lists, `1.` lists, ``` code, **bold**, `code`, [link](url).
