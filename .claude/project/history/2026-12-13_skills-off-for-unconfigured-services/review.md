# Review — skills off for unconfigured services

- **Reviewer:** fresh subagent (saw only task.md, plan.md and the diff)
- **Date:** 2026-12-13

## Major risks
<!-- Each: file:line · what can break · how to fix. "None" if none. -->

## Minor
- 

## OK / checked
- 

## Triage
<!-- For each finding: fixed / not a problem (why) / moved to a ticket (link). -->

## Self-check (small task, 2026-12-13)
- All 4 acceptance criteria covered; tested on a scratch copy: only Slack → 5 unused listed, `off` deletes + records
  version 0.4.0; jira copied back → listed again; `keep` → moves it from skills_off to skills_keep, no more question.
- No extra code: no restore script (git copy described in CLAUDE.md), no new dependency.
- Limit: the repo has no tags, so "the commit where VERSION = x" must be found by hand when restoring.
