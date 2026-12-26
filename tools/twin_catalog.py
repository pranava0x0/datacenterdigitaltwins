"""The shared, ordered catalog for the site, viewer and twin workflow (stdlib only)."""
import json
import re
from pathlib import Path


def twin_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
        raise ValueError("twin id must contain lowercase letters, digits and single hyphens")
    return value


def load_catalog(root):
    rows = json.loads((Path(root) / "twins/catalog.json").read_text())
    if not isinstance(rows, list):
        raise ValueError("catalog must be a list")
    seen = set()
    for row in rows:
        tid = twin_id(row["id"])
        if tid in seen:
            raise ValueError(f"duplicate twin id: {tid}")
        seen.add(tid)
        for key in ("title", "viewer_title", "description"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"{tid}: missing {key}")
        if row.get("kind") not in ("reference", "real-site"):
            raise ValueError(f"{tid}: invalid kind")
        if row.get("builder") not in ("design", "realsite"):
            raise ValueError(f"{tid}: invalid builder")
        if type(row.get("published")) is not bool:
            raise ValueError(f"{tid}: published must be a boolean")
    return rows


def viewer_script(rows):
    public = [{"id": r["id"], "title": r["viewer_title"]} for r in rows if r["published"]]
    return "// Generated from twins/catalog.json by tools/twin_workflow.py registry.\nwindow.TWINS = " + json.dumps(public, indent=2, ensure_ascii=False) + ";\n"
