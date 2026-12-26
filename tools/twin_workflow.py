#!/usr/bin/env python3
"""Offline twin scaffolding, ordered builds and provenance checks. See docs/twin-workflow.md."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import shlex
import subprocess
import sys
from datetime import date
from pathlib import Path

from twin_catalog import load_catalog, twin_id, viewer_script

ROOT = Path(__file__).resolve().parents[1]


def default_python(root=ROOT):
    """The project venv has pandapower for the power study; the system interpreter usually does not."""
    for cand in (root / ".venv/bin/python", root.parents[2] / ".venv/bin/python" if root.parent.name == "worktrees" else None):
        if cand and cand.is_file():
            return str(cand)
    return sys.executable


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def entry(root, tid):
    twin_id(tid)
    return next((r for r in load_catalog(root) if r["id"] == tid), None)


def evidence_errors(root, tid):
    """Validate evidence structure, not the truth of a claim or completeness of the model."""
    path = root / "twins" / tid / "evidence.json"
    if not path.exists():
        return ["missing evidence.json (legacy inputs have not been migrated)"]
    e = read(path)
    errors = []
    if e.get("schema_version") != 1 or e.get("twin") != tid:
        errors.append("evidence schema_version/twin mismatch")
    if e.get("status") != "ready":
        errors.append("evidence is draft; adjudicate inputs before building")
    if not e.get("purpose") or not e.get("limitations"):
        errors.append("state purpose and limitations")
    sources = {}
    for s in e.get("sources", []):
        sid = s.get("id")
        if not sid or sid in sources:
            errors.append("source id missing or duplicated")
        sources[sid] = s
        if not s.get("url", "").startswith(("https://", "http://")) or not s.get("title"):
            errors.append(f"source {sid}: title and URL required")
        if type(s.get("primary")) is not bool:
            errors.append(f"source {sid}: primary must be boolean")
        try:
            date.fromisoformat(s.get("accessed", ""))
        except (ValueError, TypeError):
            errors.append(f"source {sid}: accessed must be YYYY-MM-DD")
    claims = e.get("claims", [])
    if not claims:
        errors.append("record parameter-level claims, including estimates")
    fields = set()
    for c in claims:
        name = c.get("parameter")
        if not name or name in fields:
            errors.append("claim parameter missing or duplicated")
        fields.add(name)
        target = c.get("target", "")
        resolved = (root / target).resolve()
        if not target or not resolved.is_relative_to((root / "twins" / tid).resolve()) or not resolved.is_file():
            errors.append(f"{name}: target must be an existing input inside this twin")
        if c.get("value") is None or not c.get("unit") or not c.get("locator"):
            errors.append(f"{name}: value, unit and input locator required")
        if not c.get("rationale") or not c.get("uncertainty"):
            errors.append(f"{name}: rationale and uncertainty required (say unknown if unquantified)")
        conf = c.get("confidence")
        refs = c.get("source_ids", [])
        if conf not in ("confirmed", "reported", "estimate"):
            errors.append(f"{name}: invalid confidence")
        if any(s not in sources for s in refs):
            errors.append(f"{name}: unknown source id")
        if conf in ("confirmed", "reported") and (not refs or not c.get("source_locator")):
            errors.append(f"{name}: source ids and page/table/section required")
        if conf == "confirmed" and not any(sources.get(s, {}).get("primary") for s in refs):
            errors.append(f"{name}: confirmed needs a primary source")
        if c.get("validation") not in ("not-validated", "independent-model", "measurement"):
            errors.append(f"{name}: separate validation from source confidence")
    return errors


def initialize(root, tid, title, kind):
    twin_id(tid)
    rows = load_catalog(root)
    home = root / "twins" / tid
    if home.exists() or any(r["id"] == tid for r in rows):
        raise ValueError(f"{tid} already exists; init never overwrites a twin")
    home.mkdir(parents=True)
    write(home / "evidence.json", dict(schema_version=1, twin=tid, status="draft", purpose=None,
                                      limitations=[], sources=[], claims=[]))
    if kind == "real-site":
        write(home / "site.json", dict(title=title, subtitle="Draft: inputs have not been adjudicated",
                                      height_m=None, fence=None, buildings=[], roof_units={"count": None},
                                      gens=[], turbines=[], screens=[], transformers=[], config=[], sources=[], notes=[]))
    else:
        (home / "design.py").write_text(
            '#!/usr/bin/env python3\n"""Implement this reference design with tools/twinlib.py after adjudicating evidence."""\n'
            'raise SystemExit("Draft design: implement sourced geometry and power/noise/BOM inputs first")\n')
    rows.append(dict(id=tid, title=title, viewer_title=title, description="Draft: evidence and model pending.",
                     kind=kind, builder="realsite" if kind == "real-site" else "design", published=False))
    write(root / "twins/catalog.json", rows)
    print(f"Created unpublished draft twins/{tid}; complete evidence and inputs before build.")


def plan(root, row, python, through="full"):
    tid = row["id"]
    home = root / "twins" / tid
    geometry = [python, f"twins/{tid}/design.py"] if row["builder"] == "design" else [python, "tools/realsite.py", "build", tid]
    commands = [("geometry", geometry)]
    if through == "geometry":
        return commands
    if tid == "gb300-nvl72-hall":
        commands.append(("bom", [python, "tools/build_data.py"]))
    elif (home / "bom.json").exists():
        commands.append(("bom", [python, "tools/build_bom_twin.py", tid]))
    if (home / "power.json").exists():
        commands.append(("power", [python, "tools/loadflow.py", tid]))
    if len(commands) > 1:
        commands.append(("geometry-with-studies", geometry))
    commands.append(("noise", [python, "tools/noise.py", tid]))
    if (home / "site.json").exists():
        commands.append(("site-check", [python, "tools/site_check.py", tid]))
    commands.append(("data-check", [python, "tools/validate_data.py"]))
    commands.append(("page-scripts", [python, "tools/check_scripts.py", "."]))
    return commands


def preflight(root, row, through):
    tid, builder = row["id"], row["builder"]
    home = root / "twins" / tid
    required = [home / ("design.py" if builder == "design" else "site.json")]
    if row["kind"] == "real-site":
        required.append(home / "osm_geom.json")
    if through == "full" and row["kind"] == "reference":
        required += [home / x for x in ("noise.json", "power.json", "bom.json") if tid != "gb300-nvl72-hall" or x != "bom.json"]
    missing = [str(p.relative_to(root)) for p in required if not p.is_file()]
    if missing:
        raise ValueError("missing inputs: " + ", ".join(missing))
    if builder == "realsite":
        site = read(home / "site.json")
        if not isinstance(site.get("height_m"), (int, float)) or site["height_m"] <= 0:
            raise ValueError("site height_m must be positive and supported by evidence")
        fence = site.get("fence")
        if not isinstance(fence, list) or len(fence) != 4 or not all(isinstance(x, (int, float)) for x in fence) or not (fence[0] < fence[2] and fence[1] < fence[3]):
            raise ValueError("site fence must be [x0, z0, x1, z1] in local metres")
        if not site.get("buildings"):
            raise ValueError("site buildings must be selected explicitly; do not accept the nearest building by default")
        count = site.get("roof_units", {}).get("count")
        if type(count) is not int or count < 0:
            raise ValueError("roof_units.count must be a supported nonnegative integer; unknown is not zero")


def tool_deps(root, scripts):
    """The scripts a build runs plus every tools/*.py they import, directly or through each other."""
    seen, todo = set(), [p for p in scripts if p.suffix == ".py" and p.is_file()]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        try:
            tree = ast.parse(p.read_text(), str(p))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module and not node.level else []
            for n in names:
                q = root / "tools" / (n.split(".")[0] + ".py")
                if q.is_file() and q not in seen:
                    todo.append(q)
    return seen


def inputs(root, row, through):
    """Dependency set: the row's inputs, shared data, and the tools its build steps run or import.
    Editing an unrelated tool no longer invalidates the record; editing one this build uses does."""
    tid = row["id"]
    home = root / "twins" / tid
    paths = tool_deps(root, [root / a for _, cmd in plan(root, row, "python", through) for a in cmd[1:2]])
    paths |= {p for p in home.iterdir() if p.is_file()}
    paths |= {root / "requirements.lock", root / "data/noise_sources.json"}
    if row["builder"] == "realsite":
        paths.discard(home / "noise.json")  # output of the geometry builder
    if tid != "gb300-nvl72-hall":
        paths.add(root / "data/bom.json")  # shared price catalog
    else:
        paths |= set((root / "research/adjudicated").glob("*-patch.json"))
        paths |= {root / "research/raw" / n for n in ("05-bom-gb300.json", "06-supply-chain.json", "07-bom-price-fill.json")}
    if through == "geometry":  # geometry may embed already-built studies
        paths |= {root / "data" / n for n in (f"loadflow-{tid}.json", "bom.json" if tid == "gb300-nvl72-hall" else f"bom-{tid}.json")}
    return sorted(p for p in paths if p.is_file())


def outputs(root, row, through):
    tid = row["id"]
    out = root / "twins" / tid / "out"
    paths = [out / n for n in ("scene.js", "parts.csv", f"{tid}.glb", f"{tid}.usda")]
    if row["builder"] == "realsite":
        paths.append(root / "twins" / tid / "noise.json")
    if through == "full":
        paths.append(root / "data" / f"noise-{tid}.js")
        if (root / "twins" / tid / "power.json").exists():
            paths.append(root / "data" / f"loadflow-{tid}.json")
        if tid == "gb300-nvl72-hall" or (root / "twins" / tid / "bom.json").exists():
            stem = "bom" if tid == "gb300-nvl72-hall" else f"bom-{tid}"
            paths += [root / "data" / f"{stem}.{ext}" for ext in ("json", "js")]
        if tid == "gb300-nvl72-hall":
            paths += [root / "data" / f"supply_chain.{ext}" for ext in ("json", "js")]
    return sorted(paths)


def hashes(root, paths):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def manifest_path(root, tid, through):
    return root / "twins" / tid / "out" / f"build-{through}.json"


def steps(root, row, through):
    """The build steps, without the interpreter path, so a change to what a build runs makes its record stale."""
    return [[label] + cmd[1:] for label, cmd in plan(root, row, "python", through)]


def verify_manifest(root, row, through):
    p = manifest_path(root, row["id"], through)
    if not p.exists():
        return [f"no {through} build record; freshness is unverified"]
    m = read(p)
    issues = []
    if any(m.get("catalog_entry", {}).get(k) != row[k] for k in ("id", "kind", "builder")):
        issues.append("catalog build configuration changed")
    if "steps" in m and m["steps"] != steps(root, row, through):    # records written before 2026-12-07 carry no steps
        issues.append("build steps changed")
    for label, files in (("inputs", inputs(root, row, through)), ("outputs", outputs(root, row, through))):
        expected = m.get(label, {})
        actual = hashes(root, [p for p in files if p.exists()])
        for name in sorted(set(expected) | set(actual)):
            if expected.get(name) != actual.get(name):
                issues.append(f"{label}: changed/missing/new {name}")
    return issues


def build(root, row, python, through, allow_legacy):
    tid = row["id"]
    evidence = root / "twins" / tid / "evidence.json"
    errors = evidence_errors(root, tid)
    # Existing published models can be rebuilt without fabricating evidence. Drafts cannot bypass it.
    if errors and not (allow_legacy and row["published"] and not evidence.exists()):
        raise ValueError("; ".join(errors))
    if errors:
        print("WARN legacy evidence not migrated; build is not physical validation", flush=True)
    preflight(root, row, through)
    lf = root / "tools/loadflow.py"
    needs_pp = lf.is_file() and "import pandapower" in lf.read_text()
    if needs_pp and any(label == "power" for label, _ in plan(root, row, python, through)) and subprocess.run(
            [python, "-c", "import pandapower"], cwd=root, capture_output=True).returncode:
        raise ValueError(f"{python} cannot import pandapower, which the power study needs; pass --python .venv/bin/python")
    record = manifest_path(root, tid, through)
    record.unlink(missing_ok=True)  # a failed run must never retain a successful run's receipt
    before = hashes(root, inputs(root, row, through))
    for label, cmd in plan(root, row, python, through):
        print(f"[{label}] {shlex.join(cmd)}", flush=True)
        subprocess.run(cmd, cwd=root, check=True)
    after = hashes(root, inputs(root, row, through))
    if before != after:
        raise ValueError("inputs changed during build; no build record written, rerun from stable inputs")
    built = outputs(root, row, through)
    missing = [str(p.relative_to(root)) for p in built if not p.is_file()]
    if missing:
        raise ValueError("build did not produce " + ", ".join(missing))
    version = subprocess.check_output([python, "-c", "import sys; print(sys.version)"], cwd=root, text=True).strip()
    write(record, dict(schema_version=1, catalog_entry=row, through=through, python=version,
                       evidence="legacy-unmigrated" if errors else "structured-inputs-only",
                       inputs=after, outputs=hashes(root, built), steps=steps(root, row, through)))
    print(f"Recorded {record.relative_to(root)}; this records reproducibility, not measured accuracy.")
    if row["kind"] == "real-site" and through == "full":
        print("National screen was not regenerated. Run tools/screen_national.py, then site_check.py all before publishing updated national comparisons.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=ROOT)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("registry").add_argument("--check", action="store_true")
    init = sub.add_parser("init")
    init.add_argument("id", type=twin_id)
    init.add_argument("--title", required=True)
    init.add_argument("--kind", choices=("reference", "real-site"), required=True)
    for cmd in ("plan", "build", "check"):
        s = sub.add_parser(cmd)
        s.add_argument("id", help="twin id, or all for check")
        s.add_argument("--through", choices=("geometry", "full"), default="full")
        if cmd in ("plan", "build"):
            s.add_argument("--python", default=None, help="interpreter with pandapower for power studies (default: the project .venv if present)")
        if cmd == "build":
            s.add_argument("--allow-legacy", action="store_true")
        if cmd == "check":
            s.add_argument("--strict", action="store_true", help="fail on missing evidence/build records as well as stale records")
    a = p.parse_args()
    root = a.root.resolve()
    if getattr(a, "python", "unset") is None:
        a.python = default_python(root)
    try:
        rows = load_catalog(root)
        if a.command == "init":
            initialize(root, a.id, a.title, a.kind)
        elif a.command == "registry":
            path = root / "twins/index.js"
            desired = viewer_script(rows)
            if a.check:
                if not path.exists() or path.read_text() != desired:
                    raise ValueError("twins/index.js is stale; run registry")
            else:
                path.write_text(desired)
        elif a.command == "list":
            for r in rows:
                print(f"{r['id']:34} {r['kind']:10} {r['builder']:8} {'published' if r['published'] else 'draft'}")
        elif a.command == "check":
            selected = rows if a.id == "all" else [entry(root, a.id)]
            if not all(selected):
                raise ValueError(f"unknown twin: {a.id}")
            failed = False
            for row in selected:
                tid = row["id"]
                evidence = evidence_errors(root, tid)
                stale = verify_manifest(root, row, a.through)
                has_record = manifest_path(root, tid, a.through).exists()
                bad = (bool(stale) and has_record) or (a.strict and bool(evidence or stale))
                failed |= bad
                print(f"{'FAIL' if bad else 'WARN' if evidence or stale else 'ok'} {tid}")
                for issue in evidence + stale:
                    print("  " + issue)
            if failed:
                return 1
        else:
            row = entry(root, a.id)
            if row is None:
                raise ValueError(f"unknown twin: {a.id}")
            if a.command == "plan":
                for label, cmd in plan(root, row, a.python, a.through):
                    print(f"{label}: {shlex.join(cmd)}")
            else:
                build(root, row, a.python, a.through, a.allow_legacy)
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
