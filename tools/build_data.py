#!/usr/bin/env python3
"""Builds data/bom.json and data/supply_chain.json (plus .js copies for file:// pages).

Inputs
  research/raw/05-bom-gb300.json           line items from research
  research/raw/07-bom-price-fill.json      extra prices found in a second pass
  research/raw/06-supply-chain.json        raw-material-to-system graph
  research/adjudicated/*-patch.json        corrections and the cost roll-up from each review pass, applied in order
  twins/gb300-nvl72-hall/out/parts.csv     instance counts from the twin (quantities for modelled equipment)

Rules
  - A price is never invented here. Items without a sourced price keep null.
  - Roll-up and benchmark lines restate their children; they are flagged kind="rollup" and never summed with parts.
  - Quantities for equipment that exists in the 3D model come from the model's own part counts.
"""
import csv
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(ROOT, *p)
load = lambda *p: json.load(open(R(*p)))

RACKS, IT_MW, SQFT, SQM = 48, 7.536, 37178, 3454

counts = {}
with open(R("twins", "gb300-nvl72-hall", "out", "parts.csv")) as f:
    for row in csv.DictReader(f):
        counts[row["type"]] = int(row["instances"])

items = load("research", "raw", "05-bom-gb300.json")
by_id = {i["id"]: i for i in items}
for i in items:
    i["price_unit"] = "each"
    i["kind"] = "rollup" if (i["id"].endswith(("-rollup", "-benchmark")) or i["id"] == "gb300-nvl72-rack-complete") else "part"

# ---- second-pass prices
fill_path = R("research", "raw", "07-bom-price-fill.json")
if os.path.exists(fill_path):
    for f_ in json.load(open(fill_path)):
        it = by_id.get(f_["id"])
        if not it or it["unit_cost_usd_low"] is not None:
            continue
        it.update(unit_cost_usd_low=f_["unit_cost_usd_low"], unit_cost_usd_high=f_["unit_cost_usd_high"],
                  price_unit=f_["price_unit"], price_confidence=f_["confidence"], price_note=f_["note"])
        it["source_urls"] = list(dict.fromkeys(it.get("source_urls", []) + f_.get("source_urls", [])))

# ---- align names and quantities with the canonical twin (Schneider RD110)
RENAME = {
    "cdu-inrow-1350kw": "Liquid-to-liquid CDU, about 1 MW (3 per pod, 2 duty + 1 standby)",
    "ups-1000kva": "IT UPS module, 1,000 kW (3 per power train, 3+1 trains)",
    "facility-ups-240kva": "Mechanical UPS, 200 kW (CDUs and pumps), 2N",
    "diesel-gensets-2p5mw": "Diesel standby generator, 2 to 3 MW (4 x 3 MW IT, 2 x 2 MW mechanical)",
    "padmount-transformers": "MV/LV transformer (4 x 3 MVA IT, 2 x 2.5 MVA mechanical)",
    "chiller-air-cooled-3mw": "Air-cooled chiller with free cooling (6 high-temperature, 3 low-temperature)",
    "crah-fan-wall": "Fan wall for the air-cooled share of the load (6, N+1)",
    "busway-tapoff": "Overhead busway, 800 A (4 per row, 24 runs) with 63 A tap-offs",
    "lv-switchgear": "LV switchboards: 5,000 A main and distribution per IT train, 3,200 A mechanical",
    "thermal-storage-water-tank": "Thermal storage tanks, 56.8 m3 combined (5 minutes of ride-through)",
}
c = counts.get
TWIN_QTY = {   # id -> (quantity for the hall, note)
    "cdu-inrow-1350kw": (c("cdu"), "count from the twin"),
    "ups-1000kva": (c("ups"), "count from the twin"),
    "facility-ups-240kva": (c("mechups"), "count from the twin"),
    "diesel-gensets-2p5mw": (c("gen", 0) + c("mgen", 0), "count from the twin"),
    "padmount-transformers": (c("xfmr", 0) + c("mxfmr", 0), "count from the twin"),
    "chiller-air-cooled-3mw": (c("htchiller", 0) + c("ltchiller", 0), "count from the twin; chiller count is an estimate"),
    "crah-fan-wall": (c("fanwall"), "count from the twin"),
    "busway-tapoff": (c("busway"), "busway runs in the twin"),
    "thermal-storage-water-tank": (c("tank"), "count from the twin; split into two tanks is an estimate"),
    "rack-power-whips": (8, None),
    "dry-adiabatic-coolers": (None, "optional in the reference design; chillers provide free cooling"),
    "in-rack-cdu-250kw": (None, "not used: this design has room-level liquid-to-liquid CDUs"),
    "pdu-rpp-500kva": (None, "not used: busway feeds racks directly in this design"),
    "bess-site": (None, "not part of the reference design"),
    "site-main-transformer": (None, "not part of the reference design: the hall takes six medium-voltage utility feeds"),
    "utility-substation": (None, "not part of the reference design: the hall takes six medium-voltage utility feeds"),
    "onsite-gas-turbine": (None, "not part of the reference design; option for behind-the-meter power"),
    "onsite-recip-engines": (None, "not part of the reference design; option for behind-the-meter power"),
    "onsite-fuel-cells": (None, "not part of the reference design; option for behind-the-meter power"),
}
OPTIONAL = {k for k, v in TWIN_QTY.items() if v[0] is None}
for k, (q, note) in TWIN_QTY.items():
    it = by_id.get(k)
    if not it:
        continue
    if k in OPTIONAL:
        it["kind"] = "option"
        it["qty"] = None
    elif k != "rack-power-whips":
        it["qty"], it["qty_basis"] = q, "per hall"
    else:
        it["qty"] = q
    if note:
        it["qty_note"] = note
for k, name in RENAME.items():
    if k in by_id:
        by_id[k]["name"] = name

# How many priced units the hall needs when the price is not per item.
PRICE_QTY = {
    "chiller-air-cooled-3mw": (6 * 1310 + 3 * 885, "kW of installed chiller capacity (estimated unit sizes)"),
    "padmount-transformers": (4 * 3.0 + 2 * 2.5, "MVA"),
    "building-shell-core": (SQFT, "sq ft overall (3,454 m2)"),
    "fire-suppression": (SQFT, "sq ft overall"),
    "busway-tapoff": (24 * 10.8, "metres of row busway, feeders excluded"),
    "diesel-gensets-2p5mw": (4 * 3000 + 2 * 2000, "kW of standby generation"),
    "facility-ups-240kva": (2 * 200, "kW of mechanical UPS"),
    "ups-1000kva": (IT_MW, "MW of IT load"),
}

# ---- review patches, oldest first
patch = {}
for patch_path in sorted(glob.glob(R("research", "adjudicated", "*-patch.json"))):
    one = json.load(open(patch_path))
    for k, v in one.items():
        if isinstance(v, list):
            patch.setdefault(k, []).extend(v)
        elif k != "note":
            patch[k] = v
    for u in one.get("bom_updates", []):
        if u["id"] in by_id:
            if any(k.startswith("unit_cost") for k in u["set"]):      # a corrected price supersedes the earlier note
                by_id[u["id"]].pop("price_note", None)
                by_id[u["id"]].pop("price_confidence", None)
            by_id[u["id"]].update(u["set"])
            by_id[u["id"]].setdefault("adjudication", []).append(u.get("reason", ""))
    drop = {r["id"] for r in one.get("bom_remove", [])}
    items = [i for i in items if i["id"] not in drop]
    for a in one.get("bom_add", []):
        a.setdefault("price_unit", "each")
        a.setdefault("kind", "part")
        items.append(a)
    by_id = {i["id"]: i for i in items}

# ---- extended cost for the hall
MULT = {"per rack": RACKS, "per hall": 1, "per MW IT": IT_MW, "per site": 1}
for i in items:
    lo, hi = i.get("unit_cost_usd_low"), i.get("unit_cost_usd_high")
    i["ext_low"] = i["ext_high"] = None
    if lo is None or i["kind"] == "option":
        continue
    hi = lo if hi is None else hi
    if i["price_unit"] == "each":
        if isinstance(i.get("qty"), (int, float)):
            m = i["qty"] * MULT.get(i["qty_basis"], 1)
            i["ext_low"], i["ext_high"] = lo * m, hi * m
    elif i["id"] in PRICE_QTY:
        q, what = PRICE_QTY[i["id"]]
        i["ext_low"], i["ext_high"], i["ext_note"] = lo * q, hi * q, "%s %s" % (format(q, ",.0f") if q >= 100 else format(q, "g"), what)

suppliers = sorted({s["name"] for i in items for s in i.get("suppliers", [])})
bom = dict(
    meta=dict(design="NVIDIA GB300 NVL72 AI data hall, 7,536 kW IT (Schneider Electric Reference Design 110)",
              racks=RACKS, it_mw=IT_MW, overall_m2=SQM, items=len(items),
              priced=sum(1 for i in items if i.get("unit_cost_usd_low") is not None),
              suppliers=len(suppliers), built="2026-11-15"),
    cost_rollup=patch.get("cost_rollup"),
    items=items,
)
os.makedirs(R("data"), exist_ok=True)
json.dump(bom, open(R("data", "bom.json"), "w"), indent=1)
open(R("data", "bom.js"), "w").write("window.BOM = " + json.dumps(bom, separators=(",", ":")) + ";\n")

# ---- supply chain graph
sc_path = R("research", "raw", "06-supply-chain.json")
if os.path.exists(sc_path):
    sc = json.load(open(sc_path))
    nodes = {n["id"]: n for n in sc["nodes"]}
    for u in patch.get("sc_node_updates", []):
        if u["id"] in nodes:
            nodes[u["id"]].update(u["set"])
    for r in patch.get("sc_node_remove", []):
        nodes.pop(r["id"], None)
    for a in patch.get("sc_node_add", []):
        nodes[a["id"]] = a
    edges = {(e["from"], e["to"]) for e in sc["edges"]}
    edges |= {(e["from"], e["to"]) for e in patch.get("sc_edge_add", [])}
    edges -= {(e["from"], e["to"]) for e in patch.get("sc_edge_remove", [])}
    bad = [e for e in edges if e[0] not in nodes or e[1] not in nodes]
    edges = sorted(e for e in edges if e not in bad and nodes[e[0]]["tier"] < nodes[e[1]]["tier"])
    for n in nodes.values():
        n["bom_ids"] = [b for b in n.get("bom_ids", []) if b in by_id]
    out = dict(nodes=list(nodes.values()), edges=[dict(zip(("from", "to"), e)) for e in edges])
    json.dump(out, open(R("data", "supply_chain.json"), "w"), indent=1)
    open(R("data", "supply_chain.js"), "w").write("window.SC = " + json.dumps(out, separators=(",", ":")) + ";\n")
    print("supply chain: %d nodes, %d edges (%d edges dropped as dangling or not downstream)" % (
        len(nodes), len(edges), len(sc["edges"]) + len(patch.get("sc_edge_add", [])) - len(edges)))

print("bom: %d items, %d priced, %d with a hall cost, %d suppliers" % (
    len(items), bom["meta"]["priced"], sum(1 for i in items if i["ext_low"] is not None), len(suppliers)))
