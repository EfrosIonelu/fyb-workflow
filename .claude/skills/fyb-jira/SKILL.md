---
name: fyb-jira
description: Create a Jira ticket or write a Jira comment in a human, clear way. Use when the user says "hai sa facem un ticket", "scrie in jira", "pune un comentariu pe ENE-…", or wants to see a ticket / list tickets.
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

Ask **one question per message**, short, each with a suggested answer the user can accept with "da".
Skip a question when the conversation already answers it.

1. **Pentru cine?** dev / QA / PM / client. This sets the tone and the level of detail.
2. **Despre ce?** One sentence. For a comment: read the ticket first with `jira_ticket.py`.
3. **Ce trebuie să conțină?** Suggest the default sections for the audience (below); the user adds or removes.
4. **(ticket only) Tip?** Task / Story / Bug / Epic. Suggest one.

Then write the draft to the scratchpad as markdown, **show it in full**, and wait for "ok" / corrections.
Only after explicit confirmation run the script. Final answer = the script's two lines (key + link), nothing more.

## Defaults

- Project: `JIRA_PROJECT` from `.env`. Never another project.
- Assignee: the token owner (script does it). The user reassigns from the link.
- No sprint, labels, priority, components unless asked.
- Language: Romanian unless the user asks otherwise. Code, endpoints, field names stay as they are.

## Sections per audience

- **dev:** Context (2-3 rânduri) · Ce trebuie făcut · Criterii de acceptare · Note tehnice / fișiere
- **QA:** Ce s-a schimbat · Pași de testare (numerotați) · Rezultat așteptat · Ce nu e acoperit
- **PM / client:** Ce problemă rezolvă · Ce se schimbă pentru utilizator · Ce mai e de decis
- **Bug:** Ce se întâmplă · Ce ar trebui să se întâmple · Pași de reproducere · Unde (env, link Sentry)

## How to write (human, not AI)

- Short sentences. One idea per sentence. Write like a colleague, not like a report.
- Start with what the reader needs; no "Acest ticket are ca scop…".
- No filler words, no emojis, no bold everywhere, no "robust / seamless / comprehensive".
- Concrete: names of screens, endpoints, fields, numbers. If something is unknown, say "nu știm încă".
- A comment answers what was asked; open questions go in a final "Întrebări" list, each addressed to a person.
- Supported markdown: `#` headings, `-` lists, `1.` lists, ``` code, **bold**, `code`, [link](url).
