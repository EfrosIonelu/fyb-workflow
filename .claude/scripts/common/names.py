"""One naming rule for every dated file and folder under .claude/project:

    YYYY-MM-DD_<text>[_vN][.ext]      e.g. 2026-12-06_ENE-12.json, 2026-12-06_csv-import_v1/

The date comes first so `ls history/2026-12-*` filters by period and names sort by date.
When the name is taken, _v1, _v2, ... is added at the end.
"""
import re
from datetime import date as _date
from pathlib import Path

DATED = re.compile(r"^(\d{4}-\d{2}-\d{2})_(.+?)(?:_v(\d+))?$")


def slug(text, default="prompt"):
    s = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()
    if len(s) > 40:  # cut at a word boundary
        s = s[:41].rsplit("-", 1)[0]
    return s or default


def dated(parent: Path, text: str, ext: str = "", day: str = "") -> Path:
    """First free path parent/<day>_<text>[_vN]<ext>."""
    base = f"{day or _date.today().isoformat()}_{text}"
    path, n = parent / f"{base}{ext}", 0
    while path.exists():
        n += 1
        path = parent / f"{base}_v{n}{ext}"
    return path


def parse(name: str):
    """'2026-12-06_ENE-12_v1' -> ('2026-12-06', 'ENE-12', 1); None when the name is not dated."""
    m = DATED.match(name)
    return (m.group(1), m.group(2), int(m.group(3) or 0)) if m else None
