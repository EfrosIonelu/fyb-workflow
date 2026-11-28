---
name: fyb-jira
description: Create a Jira ticket or write a Jira comment in a human, clear way. Use when the user asks to create a ticket, write in Jira, comment on ENE-…, or see / list tickets (in any language).
---

# fyb-jira

Everything goes through the scripts in `.claude/scripts/` (config in `.claude/project/.env`). Run them from
`.claude/scripts/`. Use the Atlassian MCP only for things the scripts can't do.

| Need | Command |
|---|---|
| list | `python3 jira_list.py [--mine] [--open] [--jql "..."]` |
| read one | `python3 jira_ticket.py ENE-3` |
| create | `python3 jira_create.py --type Task --summary "..." --body-file <file.md> [--parent ENE-1]` |
| comment | `python3 jira_comment.py ENE-3 --body-file <file.md>` |

## Flow: ticket or comment

Ask **one question per message**, short, each with a suggested answer the user can accept with "yes".
Skip a question when the conversation already answers it.

1. **Who is it for?** dev / QA / PM / client. This sets the tone and the level of detail.
2. **What is it about?** One sentence. For a comment: read the ticket first with `jira_ticket.py`.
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
- **Bug:** What happens · What should happen · Steps to reproduce · Where (env, Sentry link)

When the change needs setup, add a **Deploy / setup** section: one-time commands on the server, cron entries,
workers (queue + command + processes), new env vars. Same rules as `fyb-slack`.

## What not to write

General information only: what the feature does, the API, how to run / deploy it. Leave out who worked on it,
where, which files were touched, what was run locally, debugging history, "I changed / I fixed".

## How to write (human, not AI)

- Short sentences. One idea per sentence. Write like a colleague, not like a report.
- Start with what the reader needs; no "The purpose of this ticket is…".
- No filler words, no emojis, no bold everywhere, no "robust / seamless / comprehensive".
- Concrete: names of screens, endpoints, fields, numbers. If something is unknown, say "not known yet".
- A comment answers what was asked; open questions go in a final "Questions" list, each addressed to a person.
- Supported markdown: `#` headings, `-` lists, `1.` lists, ``` code, **bold**, `code`, [link](url).
