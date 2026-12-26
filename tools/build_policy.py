#!/usr/bin/env python3
"""Build data/sc_policy.js for viz/supply-chain.html: US policy, gaps and bottlenecks per supply-chain step, plus themes.

Inputs: research/raw/28-us-policy-map.json (policy instruments per supply-chain node, US share, gaps, bottlenecks) and
research/raw/27-supply-chain-themes.json (what people are watching, by area of the hall). Theme -> BOM line mapping below
links each theme to parts of the 3D model. Nothing here adds a number that is not in those files.

Run:  python3 tools/build_policy.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(ROOT, *p)
pol = json.load(open(R("research", "raw", "28-us-policy-map.json")))
themes = json.load(open(R("research", "raw", "27-supply-chain-themes.json")))["themes"]
bom = {i["id"] for i in json.load(open(R("data", "bom.json")))["items"]}

THEME_BOM = {   # theme id -> BOM lines in the models (checked against data/bom.json)
    "gas-turbines-sold-out": ["onsite-gas-turbine", "diesel-gensets-2p5mw"],
    "transformers-hv-grid-equipment": ["padmount-transformers", "mv-switchgear-15kv", "site-main-transformer"],
    "behind-the-meter-gensets-recips-bess": ["diesel-gensets-2p5mw", "onsite-recip-engines", "bess-site", "ups-battery-strings"],
    "bloom-fuel-cells": ["onsite-fuel-cells"],
    "power-thermal-oem-backlogs": ["lv-switchgear", "ups-1000kva", "busway-tapoff", "static-transfer-switch", "pdu-rpp-500kva", "cdu-inrow-1350kw"],
    "800vdc-solid-state-transformers": ["power-shelf-33kw", "busbar-1400a", "busway-tapoff"],
    "liquid-cooling-at-scale": ["cdu-inrow-1350kw", "rack-manifold", "chiller-air-cooled-3mw", "crah-fan-wall"],
    "optics-fiber-cpo": ["osfp-800g-transceiver", "osfp-1p6t-transceiver", "quantum-x800-q3400", "mpo-fiber-trunks", "fibre-tray-raceway"],
    "hbm4-memory": ["b300-gpu-module", "tray-integration-assembly"],
    "firm-clean-power-nuclear-geothermal": [],
    "policy-tariffs-feoc-export": ["padmount-transformers", "busway-tapoff", "bess-site"],
    "glass-substrates": ["b300-gpu-module"],
}
for t in themes:
    t["bom"] = [b for b in THEME_BOM.get(t["id"], []) if b in bom]
    t.pop("bom_ids_hint", None)

nodes = {}
for n in pol["nodes"]:
    eff = [p.get("effect") for p in n.get("policy", [])]
    main = "restricts" if "restricts" in eff else "promotes" if "promotes" in eff else "protects" if "protects" in eff else ("gap" if n.get("gap") else "none")
    if n.get("gap") and "promotes" not in eff and main != "restricts":
        main = "gap"
    n["effect"] = main
    nodes[n["id"]] = n
out = dict(nodes=nodes, instruments=pol["instruments"], themes=themes)
open(R("data", "sc_policy.js"), "w").write("window.POL = " + json.dumps(out, separators=(",", ":")) + ";\n")
print("sc_policy: %d nodes with policy, %d instruments, %d themes" % (len(nodes), len(pol["instruments"]), len(themes)),
      {e: sum(1 for n in nodes.values() if n["effect"] == e) for e in ("restricts", "promotes", "protects", "gap", "none")})
