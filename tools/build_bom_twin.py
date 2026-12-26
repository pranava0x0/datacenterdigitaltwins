#!/usr/bin/env python3
"""Derive a BOM for another twin from the shared catalogue in data/bom.json (built for twin #1 by build_data.py).

    python3 tools/build_bom_twin.py vertiv-027

Reads twins/<id>/bom.json (racks, IT MW, building area, and per-line overrides for facility equipment) and
twins/<id>/out/parts.csv (counts). Writes data/bom-<id>.json and .js for viz/supply-chain.html?twin=<id>.

Rules, as in build_data.py: no price is invented. Per-rack lines carry over unchanged. Per-hall network lines are
scaled by rack count and tagged as such. Facility lines take their counts from the twin and their priced quantity
from the map; a facility line the map does not mention keeps its price but loses its twin #1 quantity.
"""
import copy
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TWIN = sys.argv[1]
R = lambda *p: os.path.join(ROOT, *p)
M = json.load(open(R("twins", TWIN, "bom.json")))
BASE = json.load(open(R("data", "bom.json")))
counts = {r["type"]: int(r["instances"]) for r in csv.DictReader(open(R("twins", TWIN, "out", "parts.csv")))}
RACKS, IT_MW = M["racks"], M["it_mw"]

items = []
for src in BASE["items"]:
    i = copy.deepcopy(src)
    i.pop("ext_note", None)
    ov = M["facility"].get(i["id"], {})
    if i.get("qty_basis") == "per rack" and M.get("exclude_rack_lines"):
        continue
    if i["id"] in ("gb300-nvl72-rack-complete", "it-capex-benchmark") and M.get("exclude_rack_lines"):
        continue
    if i.get("qty_basis") == "per rack":
        if M.get("rack_proxy_label"):
            i["qty_note"] = "proxy: GB300 NVL72 rack line from the RD110 reference design"
            i["confidence"] = "estimate"
    elif i["tier"] == "network" and M.get("network_scale") == 0:
        i["qty"], i["qty_note"] = None, M["network_note"]
    elif i["tier"] == "network" and isinstance(i.get("qty"), (int, float)):
        i["qty"] = max(1, round(i["qty"] * M["network_scale"]))
        i["qty_note"] = M["network_note"]
        i["confidence"] = "estimate"
    elif i.get("qty_basis") in ("per hall", "per site") and i["kind"] == "part" and not ov:
        i["qty"] = None
        i["qty_note"] = "quantity not worked out for this twin"
    if ov:
        if "qty" in ov:
            keys = ov["qty"] if isinstance(ov["qty"], list) else [ov["qty"]]      # a list sums several part types (e.g. gen + mgen)
            i["qty"], i["qty_basis"] = (sum(counts.get(k, 0) for k in keys) if any(k in counts for k in keys) else None), "per hall"
        for k in ("name", "kind", "confidence"):
            if k in ov:
                i[k] = ov[k]
        if "note" in ov:
            i["qty_note"] = ov["note"]
        if i["kind"] == "option":
            i["qty"] = None
        if ov.get("drop_price"):
            i["unit_cost_usd_low"] = i["unit_cost_usd_high"] = None
    items.append(i)

MULT = {"per rack": RACKS, "per hall": 1, "per MW IT": IT_MW, "per site": 1}
for i in items:
    lo, hi = i.get("unit_cost_usd_low"), i.get("unit_cost_usd_high")
    i["ext_low"] = i["ext_high"] = None
    if lo is None or i["kind"] == "option":
        continue
    hi = lo if hi is None else hi
    pq = M["facility"].get(i["id"], {}).get("price_qty")
    if i["price_unit"] == "each" and isinstance(i.get("qty"), (int, float)):
        m = i["qty"] * MULT.get(i.get("qty_basis"), 1)
        i["ext_low"], i["ext_high"] = lo * m, hi * m
    elif i["price_unit"] == "each" and i.get("qty_basis") == "per MW IT":
        i["ext_low"], i["ext_high"] = lo * IT_MW, hi * IT_MW
    elif pq:
        q, what = pq
        i["ext_low"], i["ext_high"], i["ext_note"] = lo * q, hi * q, "%s %s" % (format(q, ",.0f") if q >= 100 else format(q, "g"), what)
        if i.get("qty_basis", "").startswith("sq ft"):      # an area line: the quantity is this twin's area, not twin #1's
            base_q = i["qty"]
            i["qty"] = q
            if isinstance(base_q, (int, float)) and base_q != q:      # twin #1's research note quotes its own area
                i["note"] = re.sub(r"\([\d,.]+ m2 = ", "(", i.get("note", "")).replace(format(base_q, ",.0f"), format(q, ",.0f"))

by = {i["id"]: i for i in items}
g = lambda k, f: (by.get(k) or {}).get(f) or 0
net = [i for i in items if i["tier"] == "network" and i["ext_low"] is not None and i["kind"] == "part"]
elec, mech, allin = by["elec-benchmark-rollup"], by["mech-benchmark-rollup"], by["facility-allin-benchmark"]
buckets = ([] if M.get("exclude_rack_lines") else [
    dict(label=M.get("rack_proxy_label") or "NVL72 racks (%d)" % RACKS, low_usd=g("gb300-nvl72-rack-complete", "ext_low"), high_usd=g("gb300-nvl72-rack-complete", "ext_high"),
         method="%d x the complete-rack price, as for twin #1%s." % (RACKS, " (a proxy for this rack)" if M.get("rack_proxy_label") else ""), confidence="estimate" if M.get("rack_proxy_label") else "reported"),
    dict(label="Networking (scale-out switches and optics)", low_usd=sum(i["ext_low"] for i in net), high_usd=sum(i["ext_high"] for i in net),
         method="Twin #1's switch and optic counts scaled by rack count (%d of 48), at the same prices." % RACKS, confidence="estimate"),
]) + [
    dict(label="Electrical plant", low_usd=elec["ext_low"], high_usd=elec["ext_high"], method="Per-MW benchmark x %g MW, as for twin #1." % IT_MW, confidence="reported"),
    dict(label="Cooling plant", low_usd=mech["ext_low"], high_usd=mech["ext_high"], method="Per-MW benchmark x %g MW, as for twin #1." % IT_MW, confidence="reported"),
    dict(label="Building, site and fees", low_usd=max(0, allin["ext_low"] - elec["ext_low"] - mech["ext_low"]),
         high_usd=max(0, allin["ext_high"] - elec["ext_high"] - mech["ext_high"]),
         method="All-in facility benchmark x %g MW minus the electrical and cooling benchmarks." % IT_MW, confidence="estimate"),
]
bom = dict(
    meta=dict(design=M["design"], racks=RACKS, it_mw=IT_MW, items=len(items),
              priced=sum(1 for i in items if i.get("unit_cost_usd_low") is not None),
              suppliers=len({s["name"] for i in items for s in i.get("suppliers", [])}), built=BASE["meta"]["built"], twin=TWIN),
    cost_rollup=dict(buckets=buckets, rack_breakdown=None if M.get("exclude_rack_lines") else (BASE.get("cost_rollup") or {}).get("rack_breakdown"),
                     notes="Derived from twin #1's catalogue by tools/build_bom_twin.py. Facility counts come from this twin; land is left out because the datasheet describes no site." + (" " + M["rack_note"] if M.get("rack_note") else "")),
    items=items,
)
json.dump(bom, open(R("data", "bom-%s.json" % TWIN), "w"), indent=1)
open(R("data", "bom-%s.js" % TWIN), "w").write("window.BOM = " + json.dumps(bom, separators=(",", ":")) + ";\n")
lo, hi = sum(b["low_usd"] for b in buckets), sum(b["high_usd"] for b in buckets)
print("bom-%s: %d items, %d priced, %d with a hall cost | total %.0f to %.0f M USD (%.1f to %.1f M per MW)" % (
    TWIN, len(items), bom["meta"]["priced"], sum(1 for i in items if i["ext_low"] is not None), lo / 1e6, hi / 1e6, lo / 1e6 / IT_MW, hi / 1e6 / IT_MW))
for b in buckets:
    print("  %-45s %8.1f to %8.1f M" % (b["label"], b["low_usd"] / 1e6, b["high_usd"] / 1e6))
