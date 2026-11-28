"""Shared Jira helpers: .env loading, HTTP calls, markdown -> ADF. Stdlib only."""
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / "project" / ".env"


def load_env():
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    missing = [k for k in ("JIRA_URL", "JIRA_EMAIL", "JIRA_TOKEN", "JIRA_PROJECT") if not os.environ.get(k)]
    if missing:
        sys.exit(f"Lipsesc din {ENV_FILE}: {', '.join(missing)} (vezi .env.example)")
    return {
        "url": os.environ["JIRA_URL"].rstrip("/"),
        "email": os.environ["JIRA_EMAIL"],
        "token": os.environ["JIRA_TOKEN"],
        "project": os.environ["JIRA_PROJECT"],
    }


def call(cfg, method, path, body=None):
    auth = base64.b64encode(f"{cfg['email']}:{cfg['token']}".encode()).decode()
    req = urllib.request.Request(
        cfg["url"] + path,
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Basic {auth}", "Accept": "application/json", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"Jira {e.code}: {e.read().decode()[:500]}")


def browse(cfg, key):
    return f"{cfg['url']}/browse/{key}"


# ---- markdown (subset) -> Atlassian Document Format ----
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def _inline(text):
    out = []
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append({"type": "text", "text": part[2:-2], "marks": [{"type": "strong"}]})
        elif part.startswith("`") and part.endswith("`"):
            out.append({"type": "text", "text": part[1:-1], "marks": [{"type": "code"}]})
        elif part.startswith("["):
            label, href = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            out.append({"type": "text", "text": label, "marks": [{"type": "link", "attrs": {"href": href}}]})
        else:
            out.append({"type": "text", "text": part})
    return out


def md_to_adf(md):
    """Supports: # headings, - bullets, 1. numbered, ``` code blocks, paragraphs, **bold**, `code`, [link](url)."""
    content, lines, i = [], md.strip().splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            lang, code = line[3:].strip(), []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            node = {"type": "codeBlock", "content": [{"type": "text", "text": "\n".join(code)}]}
            if lang:
                node["attrs"] = {"language": lang}
            content.append(node)
            continue
        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m:
            content.append({"type": "heading", "attrs": {"level": len(m.group(1))}, "content": _inline(m.group(2))})
            i += 1
            continue
        for pattern, kind in ((r"\s*[-*]\s+(.*)", "bulletList"), (r"\s*\d+[.)]\s+(.*)", "orderedList")):
            if re.match(pattern, line):
                items = []
                while i < len(lines) and re.match(pattern, lines[i]):
                    text = re.match(pattern, lines[i]).group(1)
                    items.append({"type": "listItem", "content": [{"type": "paragraph", "content": _inline(text)}]})
                    i += 1
                content.append({"type": kind, "content": items})
                break
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,6}\s|```|\s*[-*]\s|\s*\d+[.)]\s)", lines[i]):
                para.append(lines[i].strip())
                i += 1
            content.append({"type": "paragraph", "content": _inline(" ".join(para))})
    return {"type": "doc", "version": 1, "content": content}
