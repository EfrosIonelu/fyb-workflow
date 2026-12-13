---
name: changelog
description: Write changelog entries (frontend / api / concept) for a finished task as JSON blocks and build the searchable HTML changelog site. Use when a task is closed, when the user asks what is new, asks for a changelog / release notes / documentation of a change, wants the docs site built or copied into the project, or wants a summary of what was done since the last summary / in a period (in any language).
---

# changelog

Entries live in `.claude/project/changelog/<kind>/YYYY-MM-DD_<JIRA>.json` (no ticket → `YYYY-MM-DD_<slug>.json`,
`_v1`, `_v2` … when taken). The date in the name and `"date"` in the JSON must be the same (`build.py` checks it).
Create every entry with `python3 .claude/scripts/docs/new_entry.py <kind> --jira ENE-12` (or `--title "..."`): it
copies the template from `.claude/templates/changelog/`, fills the date and picks the free name.
Images go in `.claude/project/changelog/img/` and are referenced as `img/<file>`.
`all-blocks.json` is the reference for every block type and its fields.

## Which kinds

At task close the kind is one line of the close message in `task-flow` ("Changelog: api"), not a separate
question. When the user asks for a changelog outside a close, ask "frontend / api / concept?" with your suggestion.
- **frontend:** something a user sees or does differently. Lead with a `screen` and `steps`.
- **api:** an endpoint, field, event or contract changed. One `endpoint` block per call; always a
  "Breaking changes" callout (say "None." when there are none) and "Deploy / setup" when needed
  (from `python3 .claude/scripts/git/deploy_facts.py`).
- **concept:** a new rule, term or flow the team must understand. `text` + `workflow` + a terms `table`.
One task can have 1-3 entries. Every task that changes code gets at least one entry, small or big, whatever plugin is used (a refactor with no
visible change gets a short `concept` entry). Written at close, never skipped to go faster.

## Blocks

| type | required | use for |
|---|---|---|
| `text` | `text` | a paragraph (inline `**bold**`, `` `code` ``, `[link](url)`) |
| `list` | `items`, `ordered?` | short points |
| `table` | `columns`, `rows` | fields, terms, comparisons |
| `callout` | `text`, `variant` info/tip/warning/danger | one thing that must not be missed |
| `steps` | `items` (string or `{title, text}`) | how to use, numbered |
| `code` | `code`, `language?`, `title?` | commands, snippets |
| `json` | `data`, `title?`, `open?` (depth) | a payload or stored record, collapsible |
| `endpoint` | `method`, `path`, `params?`, `request?`, `responses?`, `auth?` | one API call |
| `workflow` | `mermaid` | a flow diagram |
| `screen` | `image`, `markers?` `[{x%, y%, text}]` | screenshot with numbered pins |

A new block type = a new file in `templates/docs-site/assets/blocks/`, its `<script>` line in `index.html` and
`blocks.html`, its required fields in `BLOCKS` in `scripts/docs/build.py`, and an example in `all-blocks.json`.

## Build

- `python3 .claude/scripts/docs/build.py --check` after writing an entry: fix every error it lists.
- `python3 .claude/scripts/docs/build.py` → `.claude/project/docs/index.html` (open from disk; tree, search with `/`).
- `--out <dir>` copies the site into the project **only when the user asks**.
- Diagrams need `python3 .claude/scripts/docs/vendor_fetch.py` once (downloads into the gitignored `vendor/`).

## Summary of a period

"What was done since the last summary" → `python3 .claude/scripts/log/summary.py` (or `--since 2026-11-01
[--until 2026-11-30]`, `--dry-run` to only print). Plain text from the changelog entries, the history folders
and the pending questions, saved in `.claude/project/summaries/YYYY-MM-DD_summary.md`; the next run starts where
it stopped. The raw file gets long (a month = many entries): right after it is saved, rewrite the file's body
yourself into a short summary for the team - one line per change, grouped by area, tasks (Jira key) apart from
hotfixes, deploy steps and open questions kept - and keep the last `<!-- covered: ... -->` line unchanged (the
next run starts from it). Show the result. A status of a period on Slack → `slack-status` skill.

## Writing rules

- English, short, for the reader of that kind (user / API client / team), not for the developer who did it.
- What it does and how to use it. Not who did it, not which files changed, not debugging history.
- Real values in examples (real field names, realistic payloads), never "foo / bar".
