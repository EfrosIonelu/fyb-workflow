---
name: changelog
description: Write changelog entries (frontend / api / concept) for a finished task as JSON blocks and build the searchable HTML changelog site. Use when a task is closed, when the user asks what is new, asks for a changelog / release notes / documentation of a change, or wants the docs site built or copied into the project (in any language).
---

# changelog

Entries live in `.claude/project/changelog/<kind>/YYYY-MM-DD_<JIRA>.json` (no ticket → `YYYY-MM-DD_<slug>.json`).
Images go in `.claude/project/changelog/img/` and are referenced as `img/<file>`.
Start every entry from its template in `.claude/templates/changelog/` (`frontend.json`, `api.json`, `concept.json`).
`all-blocks.json` is the reference for every block type and its fields.

## Which kinds

At task close the kind is one line of the close message in `task-flow` ("Changelog: api"), not a separate
question. When the user asks for a changelog outside a close, ask "frontend / api / concept?" with your suggestion.
- **frontend:** something a user sees or does differently. Lead with a `screen` and `steps`.
- **api:** an endpoint, field, event or contract changed. One `endpoint` block per call; always a
  "Breaking changes" callout (say "None." when there are none) and "Deploy / setup" when needed
  (from `python3 .claude/scripts/git/deploy_facts.py`).
- **concept:** a new rule, term or flow the team must understand. `text` + `workflow` + a terms `table`.
One task can have 1-3 entries. A pure refactor with no visible change → no entry.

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

## Writing rules

- English, short, for the reader of that kind (user / API client / team), not for the developer who did it.
- What it does and how to use it. Not who did it, not which files changed, not debugging history.
- Real values in examples (real field names, realistic payloads), never "foo / bar".
