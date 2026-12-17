---
name: task-flow
description: The working flow for every piece of work - at the start decide ticket or no ticket, branch, and whether anything will be reported; during the work, when a bug is found, offer a Jira comment or a new ticket; at the end, report (Jira comment, Slack message, PR) only what is worth reporting, always with the user's approval. Use at the start of any implementation work, when a bug is found, and when a task or fix is finished (in any language).
---

# task-flow

The user is a senior developer working with a team. Write to Jira or Slack only when the post helps someone
else. Never post just to have posted something.

## 0. What is configured

`python3 .claude/scripts/status.py` once per session. A service marked `skip` does not exist for this
session. Do not use its skills, do not mention it in questions, and do not use an MCP server instead.
- Jira not configured: no tickets, no comments. Branches still work (`hotfix/…` or a name the user gives).
- Slack not configured: no announcements.
- GitHub not configured: PRs only through `gh` if the user has it, otherwise tell the user the branch to open the PR from.

The same output lists the recommended plugins (`ponytail`, `superpowers`, `graphify`):
- `missing` → ask the user **once**, in one message for both, with the install command the script prints and one
  line on what each gives. Ponytail and Superpowers are installed by the user (`/plugin` commands); Graphify you may install
  yourself after their ok. Then go on with the task, don't wait for the install.
- The user says no → `python3 .claude/scripts/status.py --decline <name>` and go on without it. Don't mention it again.
- `declined` → never ask. Work without it (no Superpowers skills, no `graphify` commands).

A `skills` line lists the skills of services that are not configured. Ask once, in the same message as the
plugins: "Delete the unused skills X, Y? They can be brought back from git." Yes → `status.py --skills off`,
no → `status.py --skills keep`.

## 1. Start: classify the work

Decide from the prompt, then confirm in **one** short question with your suggestion. Skip the question when
the prompt already says it. The same question carries the size: **small** (Ponytail only, no plan, no
subagents) or **big** (Superpowers process too). See "Plugins" in `CLAUDE.md`.
Example: "Small fix, no ticket, `hotfix/20261206`, nothing to report. OK?"

| Work | Ticket | Branch | Report |
|---|---|---|---|
| Jira ticket given (ENE-12) | read it: `jira/ticket.py ENE-12` | `feature/ENE_12` | at the end (step 3) |
| New feature, no ticket yet | offer to create one (`jira` skill) | `feature/<new key>` | at the end |
| Bug, worth tracking | offer: comment on an existing ticket, or a new Bug ticket | `feature/<key>` | problem now, fix at the end |
| Small bug / quick fix | none. Don't offer a ticket | `hotfix/YYYYMMDD` | only the PR, if any |
| Local work, refactor, exploring | none | stay, or ask | nothing, unless the prompt asks |

Rules:
- **Bug at the start:** only if Slack is configured, ask once: "Post this on Slack as well?" Default **no**
  unless it affects other people (shared environment down, a blocked teammate, data issue).
- Branch: `python3 .claude/scripts/git/branch.py ENE-12 --create` or `--hotfix --create`. An existing branch is
  never reused: the script picks `_v1`, `_v2`, … See the `git-pr` skill.
- Code changes → start the history folder with the prompt in it (`worklog` skill) before the first edit. Mandatory for every task,
  small or big, whatever plugin is used (Ponytail, Superpowers); never skipped to go faster.

## 2. During the work: a bug is found

Only for a real problem that someone else should know about. A typo or a one-line fix you make anyway is not one.
1. Say what you found in 2-3 lines (what fails, where, impact).
2. If Jira is configured, ask **one** question:
   - a related ticket exists → "Add a comment to ENE-12 with the problem?"
   - none exists → "Create a Bug ticket, or just fix it?"
3. Draft → show in full → wait for "ok" → post (`jira` skill).
4. When the fix is done, write a short closing comment on the **same** ticket: what was wrong, what is fixed,
   where it is (PR / branch). Ask first. This shows that the problem was raised and then fixed.

Improvements: comment only when they change something others use (an API, a screen, a deploy step). Keep it
high level: one or two lines.

## 3. End: what to report

Pick the case and offer it. Always: draft in the console → user approves → post. Nothing is posted without "ok".

**Case 1: my ticket, finished.** The user created or owns the ticket and nobody waits on it.
- Jira: optional short closing comment (a line in the close message).
- Slack: a short "done" line is enough: ticket + title + PR link + ticket status.

**Case 2: someone else continues it.** For example, the API is done and the frontend needs it.
- Jira comment and Slack message with the details the other person needs: what is ready (routes with method,
  params, response; commands; events), what they have to do, how to try it (env / URL), what is still open.
- Add the ticket status and, if the last comment asked for something, say that it is done:
  "API part done. The last comment (pagination on `/patients`) is done."
- Mention the person (`@name` on Slack). Ask the user who it is if it is not clear.

**Case 3: nothing to report.** No ticket, or no details anyone else needs → no Slack, no Jira, no question
about it. Only if the prompt asks for it. History and changelog are still written.

PR: at the end of every branch, offer the PR (`git-pr` skill). When the task is also announced, put the PR
link in the same Slack message. Don't post twice.

### One close message

Never ask the closing questions one by one (PR? Jira? Slack? PR on Slack? changelog?). Send **one** message
with every step and your suggestion, and leave out the lines that don't apply (service not configured, Case 3).
The `Changelog` line is never left out when code changed, and `task.md` "Result" is filled at every close:

~~~
Close ENE-12:
  Commit                 ENE-12: - feature: patient CSV import
  PR → <base>            yes
  Jira comment           yes (hand-over for frontend)
  Slack                  yes (PR link in the same message)
  Changelog              api
OK? (or tell me what to change)
~~~

After "ok", write all the drafts and show them **together**, then post them after a second "ok". The user may
change single lines ("no Slack", "changelog frontend too"); don't ask again about the ones they kept.

## How to ask

- Outside the close (see "One close message"), one question per message, short, with your suggestion first:
  "Create a Bug ticket, or just fix it? (suggested: just fix)".
- Don't repeat a question the user already answered in this session.
- Show the full draft that will be posted, in English. Talk to the user in their language.
