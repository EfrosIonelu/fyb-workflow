# Team workflow

- Start of any code work: follow the `task-flow` skill (ticket or not, branch, what will be reported).
- `python3 .claude/scripts/status.py` shows which services are configured and whether the recommended plugins
  are installed (Ponytail, Superpowers, Graphify). Missing → ask the user once to install them; a "no" is saved with
  `status.py --decline <name>` and never asked again (see `task-flow`). A service that is not configured
  is skipped completely: no skill for it, no questions about it, no MCP replacement.
- `status.py` also lists the skills of services that are not configured: ask the user once whether to delete them
  (`status.py --skills off`) or keep them (`--skills keep`). To bring one back: copy `.claude/skills/<name>` from
  `workflow.source` (`config.json`) at the commit where `.claude/VERSION` = `workflow.version` (tag `v<version>`
  if it exists), then move it from `skills_off` to `skills_keep`.
- Nothing goes to Jira, Slack or GitHub without showing the full text first and getting an "ok".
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

## Plugins: Ponytail, Superpowers, Graphify

Ponytail decides how much code is written, Superpowers decides the process on big tasks, Graphify finds code.
These rules override the plugins' own defaults (both say they come first; this file decides).

- Size the task at the start (`task-flow` start question): **small** = CRUD, small bug fix, config, UI tweak,
  one well-defined change; **big** = a feature over several files, architecture, a hard bug.
- Small task: Ponytail only. No Superpowers skills, no plan, no subagents, no Superpowers docs.
- History and changelog are mandatory for every code change, small or big, with or without Ponytail / Superpowers:
  the history folder (`worklog`) before the first edit, the changelog entry (`changelog`) at close.
  Every prompt about the task is saved word for word in its `prompt.md`, with a Jira ticket too, also the later ones.
  Never skipped to go faster; "no plan" on a small task does not mean no history.
- Big task: Superpowers for the process (plan, systematic debugging, review), only when the user agrees;
  Ponytail rules for the code itself (reuse, standard library, no new dependency for a few lines).
- Tests: one small test for non-trivial logic (branch, loop, parser, money, security). Test-first (TDD) only
  on big tasks or when the user asks. A bug fix gets a test that fails before the fix, when the code has tests.
- Ponytail mode `full`. Not `ultra`: requirements from a ticket are not cut without asking the user.
- Shortcuts are allowed when marked `shortcut: <the limit>, <when to upgrade>`; mention them at close.
- The fresh review subagent (`worklog`) reviews against `prompt.md`, `task.md` and `plan.md`: missing requirements count,
  not only extra code.
- Subagents: only when they save real work. Plans for subagents: few, grouped tasks (about 4-5 per feature,
  e.g. entities, admin, import/export, API), not one per small piece; each starts a new agent with its own context.
- Each implementer brief gives the correct path to the spec, only the spec section the task needs,
  and 2-3 existing files to copy the pattern from, so the agent does not explore the project again.
- Avoid redundant code reviews and repeated file reads. Prefer cheaper models for delegated work.
- If the project has a `graphify-out/` (at the root or in an app folder, e.g. `control-plane/graphify-out/`), run
  graphify from the folder that holds it. Before broad grep or reading many files: `graphify def|callers|importers
  <name>` for one symbol, `graphify query "..."` for a feature across files. After a code change, `graphify update .`;
  docs and images need `/graphify --update`. No graph → work as usual; don't build one without asking.
- A plugin the user declined (`status.py` says `declined`) is not used and not mentioned.
- Explicit user requests to use (or not use) a plugin always win.
