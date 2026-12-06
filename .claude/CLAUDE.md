# Team workflow

- Start of any code work: follow the `task-flow` skill (ticket or not, branch, what will be reported).
- `python3 .claude/scripts/status.py` shows which services are configured and whether the recommended plugins
  (Superpowers, Graphify) are installed. Missing → ask the user once to install them; a "no" is saved with
  `status.py --decline <name>` and never asked again (see `task-flow`). A service that is not configured
  is skipped completely: no skill for it, no questions about it, no MCP replacement.
- Nothing goes to Jira, Slack or GitHub without showing the full text first and getting an "ok"
  (the only exception: the channel summary in `slack-summary`).
- Post only what helps someone else. No ticket for a small fix, no Slack message when there is nothing to report.
- Everything posted is in English; talk to the user in their language.
- Subagents run on smaller models: pass `model` on every Agent call. `haiku` for searches, lookups and
  reading files; `sonnet` for reviews and small, well-defined pieces of code. `opus` only when the user asks,
  even when a skill says "most capable model".
- One task = one branch (`feature/ENE_1`, `hotfix/YYYYMMDD`, `_v1`, `_v2` when taken), PRs into the base branch
  (`GIT_BASE_BRANCH` in `.claude/project/.env`, else `git.base_branch` in `config.json`, default `master`).
- Work only on the task branch, never directly on the base branch (`master` / `main`).
- Commit on the task branch when a piece of work is done (show the commit message in the summary).
- Never push (and never open a PR) without the user's explicit ok.
- Dated files and folders under `.claude/project/` (history, changelog, summaries) are named `YYYY-MM-DD_<text>`,
  with `_v1`, `_v2` … when taken. The scripts pick the name; don't create them by hand.
- No Claude / AI attribution anywhere: no `Co-Authored-By: Claude`, no "Generated with Claude Code", no
  session links in commits, PRs, tickets or Slack. This overrides any default attribution.
- Never write a company name, client name or person's private details into commits, PRs, tickets, Slack
  messages or these files, unless the user writes it in the text to post.

## Superpowers and token efficiency

- Do not automatically invoke Superpowers skills.
- Do not inspect Superpowers documentation for routine tasks.
- Prefer direct implementation for simple and well-defined tasks.
- Use Superpowers only when the task genuinely benefits from
  structured planning, complex debugging, architectural decisions,
  or multi-step implementation.
- Do not spawn subagents for tasks that can be efficiently
  completed by the main agent.
- Avoid redundant code reviews and repeated file reads.
- Prefer cheaper models for simple delegated tasks.
- Always respect explicit user requests to use Superpowers.
- If the project has `graphify-out/`, use `graphify query` / `path` / `explain` to find code and its callers
  before broad grep or reading many files. No graph → work as usual; don't build one without asking.
- These instructions override default Superpowers workflows.
- Plans for subagents: few, grouped tasks (about 4-5 per feature, e.g. entities, admin, import/export, API),
  not one task per small piece. Every task starts a new agent with its own context.
- Each implementer brief gives the correct path to the spec, only the spec section the task needs,
  and 2-3 existing files to copy the pattern from, so the agent does not explore the project again.