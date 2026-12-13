# dev-workflow

A `.claude/` folder you copy into projects: skills, scripts and templates for working with
Jira, Slack, GitHub and Sentry from Claude Code.

## Quick start

1. Copy `.claude/` into the project.
2. `cp .claude/project/.env.example .claude/project/.env` and fill in the services you use.
   A service left empty is skipped: its skills don't run.
3. `python3 .claude/scripts/status.py` shows what is configured.
4. Optional, off by default: the Atlassian and Slack MCP servers. The scripts don't need them, and they add
   ~1-1.5k tokens to every session. To turn them on: `cp .claude/templates/mcp.json .mcp.json`, restart
   Claude Code, then `/mcp` → authenticate `atlassian` and `slack`.

## Recommended for everyone on the team

Install these once per machine (user level, not in the project). `status.py` checks them; when one is missing
Claude asks once. If you say no, it is saved in `~/.claude/workflow-declined.json` and not asked again
(`python3 .claude/scripts/status.py --undecline graphify` to be asked again).

- **[Ponytail](https://github.com/DietrichGebert/ponytail)** - "lazy senior dev" rules: the smallest change that
  solves the task, reuse before writing, no new dependency for a few lines. Always on (mode `full`). Needs Node.js.
  Send the two lines as separate prompts:
  ```
  /plugin marketplace add DietrichGebert/ponytail
  /plugin install ponytail@ponytail
  ```
  Useful: `/ponytail-review` (current diff), `/ponytail-debt` (all `shortcut:` comments), `/ponytail off` for one session.
- **Superpowers** - structured planning, debugging and review skills. Used only on big tasks; small ones run on
  Ponytail alone (rules in `.claude/CLAUDE.md`, "Plugins").
  ```
  /plugin marketplace add obra/superpowers-marketplace
  /plugin install superpowers@superpowers-marketplace
  ```
- **[Graphify](https://github.com/Graphify-Labs/graphify)** - turns the codebase into a knowledge graph that Claude
  queries instead of reading and grepping files again every session. Code is parsed locally (tree-sitter, no
  model, no upload). Needs Python 3.11+ and `uv` (or `pipx`).
  ```
  uv tool install graphifyy     # package name has two y's; other graphify* packages are not this one
  graphify install              # sets it up for Claude Code
  ```
  In a project: `/graphify .` builds the graph into `graphify-out/` (`graph.html`, `GRAPH_REPORT.md`,
  `graph.json`). Optional: `graphify hook install` rebuilds it on commit / checkout; after `git pull` run
  `graphify update .`. Add `graphify-out/` to the project's `.gitignore`, unless the team decides to share one graph.

New files under `.claude/` that are not in `.gitignore` are staged automatically (`git add`, never a commit)
by a PostToolUse hook in `.claude/settings.json`.

## Flow

`task-flow` runs at the start of every piece of work:

| Work | Branch | Reported |
|---|---|---|
| Jira ticket | `feature/ENE_1` (`_v1`, `_v2` if taken) | Jira comment / Slack at the end, if someone needs it |
| Bug worth tracking | `feature/<key>` | comment with the problem, then "fixed" on the same ticket |
| Small fix | `hotfix/20261201` (`_v1`, …) | only the PR |
| Local work | - | nothing, unless asked |

Every post (Jira, Slack, PR) is shown first and sent only after "ok". PRs go into `GIT_BASE_BRANCH` (default `master`).

## Scripts (no model tokens)

```
.claude/scripts/
├── status.py                  which services are configured
├── common/env.py              .env + config.json loading (shared)
├── jira/      list.py · ticket.py · create.py · comment.py
├── slack/     post.py · history.py
├── sentry/    list.py · issue.py · ignore.py · resolve.py · to_slack.py
├── github/    pr_list.py · pr_create.py
├── git/       branch.py · deploy_facts.py · auto_add.py (hook)
├── docs/      build.py · new_entry.py · vendor_fetch.py
└── log/       history_new.py · questions.py · tokens_report.py · summary.py
```

```
python3 .claude/scripts/status.py
python3 .claude/scripts/jira/list.py --open --mine
python3 .claude/scripts/jira/ticket.py ENE-3
python3 .claude/scripts/git/branch.py ENE-1 --create
python3 .claude/scripts/git/branch.py --hotfix --create
python3 .claude/scripts/git/deploy_facts.py
python3 .claude/scripts/github/pr_create.py --title "ENE-1 ..." --body-file pr.md
python3 .claude/scripts/github/pr_list.py
python3 .claude/scripts/slack/post.py "message"
python3 .claude/scripts/slack/history.py --days 7
python3 .claude/scripts/sentry/list.py --limit 25
python3 .claude/scripts/sentry/issue.py APP-CORE-1A
python3 .claude/scripts/sentry/to_slack.py --env sandbox --period 24h --dry-run
```

## Skills

- `task-flow`: start → work → close; when to create tickets, comment, post on Slack
- `git-pr`: branch names, pull requests, PR note on Slack
- `jira`: tickets and comments (problem, fixed, hand-over)
- `slack`: channel announcements (done, hand-over, feature, server setup)
- `slack-summary`: summary of the channel, posted back to the channel
- `sentry`, `sentry-fix`, `sentry-slack`: Sentry errors: read, fix, post
- `changelog`: changelog entries + HTML site + summary since the last summary
- `worklog`: history of each task (task, plan, review, questions, tokens)

Unused skills: when a service is not configured, `status.py` lists its skills (`git-pr` only when GitHub is not
configured and `gh` is missing) and Claude asks once to delete them, so they don't load in every session.
`status.py --skills off` deletes them and records them in `config.json` → `workflow.skills_off` with the
`VERSION`; `--skills keep` keeps them and stops the question. A new copy of `.claude/` brings them back: the
question comes again. To restore one later, copy `.claude/skills/<name>` from `workflow.source` at that version.

Everything posted to Jira / GitHub / Slack is in English. General rules for Claude: `.claude/CLAUDE.md`.

Current version: `.claude/VERSION`.
