# fyb-workflow

Folderul `.claude/` care se copiază în proiecte: skills, scripturi și template-uri pentru
lucrul cu Jira, Slack, GitHub și Sentry.

## Start rapid

1. Copiază `.claude/` și `.mcp.json` în proiect.
2. `cp .claude/project/.env.example .claude/project/.env` și completează token-urile.
3. Repornește Claude Code, apoi `/mcp` → autentifică `atlassian` și `slack`.

## Scripturi (fără tokeni de model)

```
python3 .claude/scripts/jira_list.py --open --mine
python3 .claude/scripts/jira_ticket.py ENE-3
python3 .claude/scripts/mr_list.py
python3 .claude/scripts/slack_post.py "mesaj"
```

Versiunea curentă: `.claude/VERSION`.
