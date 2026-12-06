---
name: git-pr
description: Branch naming and pull requests - every task on its own branch (feature/ENE_1, hotfix/20261201, with _v1, _v2 when the name is taken), PRs into the base branch, and an optional Slack note about the new PR. Use when starting work on a ticket or a fix, when the user asks for a branch, a PR / pull request, or wants to push the work (in any language).
---

# git-pr

| Need | Command |
|---|---|
| branch for a ticket | `python3 .claude/scripts/git/branch.py ENE-1 [--create]` |
| branch for a fix with no ticket | `python3 .claude/scripts/git/branch.py --hotfix [--create]` |
| base branch | `python3 .claude/scripts/git/branch.py --base` |
| open a PR | `python3 .claude/scripts/github/pr_create.py --title "..." --body-file <pr.md> [--draft]` |
| list PRs | `python3 .claude/scripts/github/pr_list.py [--state all]` |

## Branches

- One task = one branch. Separate branches make it easy to deploy one task to live without the others.
- Ticket: `feature/ENE_1`. No ticket (small bug): `hotfix/20261201` (today, `YYYYMMDD`).
- If the name already exists (locally or on origin), the script adds `_v1`, `_v2`, `_v3`, … Never commit on an
  existing branch of another task, and never reuse an old branch for new work.
- New branches start from `origin/<base>`. The base comes from `GIT_BASE_BRANCH` in `.claude/project/.env`, then
  `config.json` `git.base_branch`, default `master`.
- `--create` switches to the new branch. Uncommitted changes go with it, and the script says so.

## Commit message

First line: the ticket key from the branch, then a colon. Then one line per change, `- <type>: <what>`.
Types: `feature`, `fix`, `refactor`, `docs`, `test`, `chore`. English, from the reader's side.

~~~
ENE-12:
- feature: patients can be imported from a CSV file
- fix: pagination on the import errors list
~~~

- `feature/ENE_12` or `feature/ENE_12_v1` → `ENE-12:` (with a dash, so Jira links the commit).
- `hotfix/20261201` (any suffix) → `Hotfix 20261201:`.
- Other branch → its name (`my-branch:`); on the base branch itself, ask.
- No `Co-Authored-By` or other Claude / AI trailer (see `CLAUDE.md`).
- Show the message before committing; it is part of the close message in `task-flow`.

## Pull request

Commits on the task branch are fine without asking. Push and PR only after the user's ok. Then:
1. `git push -u origin <branch>`.
2. Write `pr.md` in the scratchpad, **English**:
   - Title: `ENE-1 <ticket summary>`. Hotfix: `Hotfix: <what is fixed>`. The key in the title links the PR to Jira.
   - Body: what changes (2-5 bullets, from the reader's side), how to test, deploy / setup if any (from
     `python3 .claude/scripts/git/deploy_facts.py`, same rules as the `slack` skill), `Jira: <link>`. No file lists, no story of the work, no "Generated with Claude Code" line.
3. Show the title and body, wait for "ok", then run `pr_create.py`. Final answer = its two lines.
4. GitHub not configured but `gh` is installed: `gh pr create --base <base> --title ... --body-file pr.md`.
   Neither one: give the user the branch name and the base.

## Slack note about the PR

Only if Slack is configured. Part of the close message in `task-flow`, not a separate question. Suggest
**yes** when someone has to review or deploy it, or when it closes a ticket others wait on. Otherwise **no**.
When the task itself is announced (case 1 / 2 in `task-flow`), the PR goes in that message. Don't post a second one.

~~~
*PR #42* · ENE-1 Patient import API → `master`
Partners can upload patients as CSV. Needs `php artisan migrate --force` on deploy.
<https://github.com/org/repo/pull/42|PR #42> · <https://your-company.atlassian.net/browse/ENE-1|ENE-1> (In review)
~~~

Hotfix: `*Hotfix PR #43* · <what is fixed, one line> → master` + link.
Show the message, wait for "ok", post with `slack/post.py --file`.
