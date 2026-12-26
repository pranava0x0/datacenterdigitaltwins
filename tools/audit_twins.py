#!/usr/bin/env python3
"""Inventory modeled capabilities and source coverage; no builds or network calls."""
import argparse
from collections import Counter
import json
from pathlib import Path

from twin_catalog import load_catalog
import noise_data


def audit(root):
    rows = []
    for row in load_catalog(root):
        tid = row["id"]
        home = root / "twins" / tid
        scene = home / "out/scene.js"
        if not scene.exists():
            rows.append({"id": tid, "status": "unbuilt", "published": row["published"]})
            continue
        raw = scene.read_text()
        s = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
        counts = Counter(s["types"][p[0]]["key"] for p in s["parts"])
        noise = json.loads((home / "noise.json").read_text()) if (home / "noise.json").exists() else {}
        acoustic_keys = {k for role, keys in noise.get("keys", {}).items()
                         if role in ("gen", "mgen", "chiller", "drycooler", "xfmr") for k in keys}
        if noise.get("turbine_key"):
            acoustic_keys.add(noise["turbine_key"])
        # Candidates only: e.g. indoor fan walls may be intentionally absent from an outdoor model.
        omitted = {k: n for k, n in sorted(counts.items())
                   if any(w in k for w in ("fan", "tower")) and k not in acoustic_keys}
        lf = root / "data" / f"loadflow-{tid}.json"
        standalone = json.loads(lf.read_text()) if lf.exists() else None
        embedded = s.get("meta", {}).get("power")
        rows.append(dict(id=tid, kind=row["kind"], builder=row["builder"], published=row["published"],
                         part_instances=len(s["parts"]), part_types=len(s["types"]),
                         type_confidence=dict(sorted(Counter(t.get("info", {}).get("confidence", "unlabelled") for t in s["types"]).items())),
                         energy_model=bool(s.get("meta", {}).get("model")), power_study=lf.exists(),
                         embedded_power_matches=(embedded == standalone) if standalone else None,
                         noise_results=noise_data.exists(root, tid),
                         structured_evidence=(home / "evidence.json").exists(),
                         acoustic_source_coverage_review=omitted))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    rows = audit(a.root)
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(json.dumps(rows, indent=2) + "\n")
    for r in rows:
        if r.get("status") == "unbuilt":
            print(r["id"], "unbuilt")
            continue
        print(f"{r['id']:34} energy={r['energy_model']} power={r['power_study']} noise={r['noise_results']} embedded_power_matches={r['embedded_power_matches']}")
        if r["acoustic_source_coverage_review"]:
            print("  Review acoustic omissions (not automatically errors):", r["acoustic_source_coverage_review"])
    # A concrete consistency failure; coverage candidates remain a review task.
    return int(any(r.get("embedded_power_matches") is False for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
