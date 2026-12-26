#!/usr/bin/env python3
"""Build data/cooling.js for viz/cooling.html from the research files.

Inputs: research/raw/23-cooling-options.json (cooling options and their supply chains, agent research, tagged) and the
digital-twin practice notes in research/raw/22-digital-twin-practice.md, condensed below with their source links.
Nothing here adds a number that is not in those files; unknown values stay null and the page shows them as not found.

Run:  python3 tools/build_cooling.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = json.load(open(os.path.join(ROOT, "research", "raw", "23-cooling-options.json")))
opts = src["options"]

# US-first number updates from research/raw/25-*.json. A US-sourced value replaces an earlier one; a non-US value only
# fills a gap. Every applied number is kept with its source under option["metrics"] so the page can show provenance.
CORE = {"density_kw_max", "pue_range", "wue_l_per_kwh", "supply_temp_c"}
# Fleet-wide or loosely matched figures stay in the detail table only, so the comparison row does not overstate them.
NO_PROMOTE = {("air-crah-raised-floor", "pue_range"), ("hr-adiabatic-hybrid", "wue_l_per_kwh"), ("hr-heat-reuse", "supply_temp_c")}
by_id = {o["id"]: o for o in opts}
for name in ("25-cooling-us-rack.json", "25-cooling-us-heat-rejection.json"):
    path = os.path.join(ROOT, "research", "raw", name)
    if not os.path.exists(path):
        continue
    patch = json.load(open(path))
    for u in patch.get("updates", []):
        o = by_id.get(u.get("id"))
        if not o or u.get("value") is None:
            continue
        o.setdefault("metrics", []).append({k: u.get(k) for k in ("field", "value", "unit", "note", "url", "publisher", "us_source", "quote", "confidence")})
        f = u.get("field")
        if f in CORE and (o["id"], f) not in NO_PROMOTE:
            cur = o.get(f)
            empty = cur is None or (isinstance(cur, list) and all(v is None for v in cur))
            if empty or u.get("us_source"):
                v = u["value"]
                if f in ("pue_range", "wue_l_per_kwh") and not isinstance(v, list):
                    v = [v, v]
                if f in ("density_kw_max", "supply_temp_c") and isinstance(v, list):
                    v = max(x for x in v if x is not None)
                if not (empty is False and o.get("_us_" + f)):   # keep the first US value once one is set
                    o[f] = v
                if u.get("us_source"):
                    o["_us_" + f] = True
    for a in patch.get("supply_chain_add", []):
        o = by_id.get(a.get("id"))
        if o:
            o.setdefault("supply_chain", []).append({k: a.get(k) for k in ("component", "companies", "chokepoint", "note", "confidence", "url")})
for o in opts:
    for k in [k for k in o if k.startswith("_us_")]:
        o.pop(k)

# Corrections after review against the twins themselves.
TWIN_USE = {   # which twin uses which option, from the twins' design scripts
    "air-crah-raised-floor": ["twin2"],                 # Vertiv CW205 perimeter units (no raised floor is modelled)
    "air-fan-wall-hac": ["twin1", "twin3"],
    "dtc-single-phase": ["twin1", "twin2", "twin3"],
    "hr-air-chiller-free-cooling": ["twin1", "twin2", "twin3", "twin4"],   # RD110 chillers, Vertiv FF3135, RD121 XCAF for the fan-wall loop
    "hr-adiabatic-hybrid": ["twin3"],                   # RD121 Guntner adiabatic dry coolers for the 36/48 C loop
}
for o in opts:
    if o["id"] in TWIN_USE:
        o["used_by_twins"] = TWIN_USE[o["id"]]

TWINS = {
    "twin1": dict(name="Twin #1: Schneider RD110, GB300 NVL72", loops="Rack coolant via 9 CDUs; fan walls for the air share; air-cooled chillers with free cooling",
                  href="../viewer/?twin=gb300-nvl72-hall"),
    "twin2": dict(name="Twin #2: Vertiv #027, GB300 NVL72", loops="Two XDU1350 CDUs per pod; CW205 perimeter air units; FF3135 free-cooling chillers with 30% glycol",
                  href="../viewer/?twin=vertiv-027"),
    "twin4": dict(name="Twin #4: Vantage VA2, Sterling (estimated)", loops="About 78 roof units seen on satellite imagery (air-cooled chillers or condensers); cooling design not public",
                  href="../viewer/?twin=vantage-va2"),
    "twin3": dict(name="Twin #3: Schneider RD121, AMD Helios", loops="TCS 40/49.3 C via MCDU-70 CDUs; CDU primary 36/48 C to adiabatic dry coolers; 20/30 C chilled water to fan walls",
                  href="../viewer/?twin=amd-helios-rd121"),
}

PRACTICE = dict(
    lifecycle=[
        dict(stage="Site selection", content="Site conditions, weather, grid and microgrid options", decision="Fuel and renewable mix, how much free cooling the climate allows",
             evidence="Vendor descriptions (Siemens, Jacobs)", tag="vendor claim"),
        dict(stage="Concept design", content="Reference design, rack density, equipment libraries (SimReady 3D assets)", decision="Air or liquid, equipment sizing, redundancy scheme",
             evidence="NVIDIA, Jacobs and Siemens blueprint descriptions", tag="confirmed"),
        dict(stage="Detailed design", content="Airflow CFD, electrical one-lines and studies, 1D cooling-plant simulation, bill of materials", decision="Layout, one-line, design margins (20 to 30% over-provisioning is common)",
             evidence="Cadence, ETAP, Siemens Amesim, PTC in the NVIDIA DSX blueprint", tag="confirmed"),
        dict(stage="Construction and commissioning", content="4D schedule, construction data thread, rehearsal of operations before hand-over", decision="Sequencing, virtual commissioning",
             evidence="Jacobs; CoreWeave reports shorter validation with no figure", tag="vendor claim"),
        dict(stage="Operations", content="Live telemetry from building and IT management systems, what-if studies, control agents", decision="Capacity, failure what-ifs, shifting load, cooling set-points",
             evidence="Phaidra claims about 10% more compute; Cadence up to 30% energy savings", tag="vendor claim"),
        dict(stage="Retrofit", content="Survey-calibrated CFD of an existing site", decision="Recover stranded capacity, plan air-to-liquid conversion",
             evidence="Cadence healthcare case; no named air-to-liquid retrofit with measured results found", tag="vendor claim"),
    ],
    platforms=[
        dict(name="NVIDIA Omniverse DSX blueprint", models="Ties partner tools together on OpenUSD to “simulate layouts, power topologies, thermal behavior and operational policies” before construction.",
             tag="confirmed", url="https://nvidianews.nvidia.com/news/nvidia-releases-vera-rubin-dsx-ai-factory-reference-design-and-omniverse-dsx-digital-twin-blueprint-with-broad-industry-support"),
        dict(name="Cadence Reality Digital Twin (6Sigma lineage)", models="Data-center CFD for air, liquid and hybrid cooling; validated equipment library; NVIDIA GB300 NVL72 model. Bought Future Facilities in 2022 (customers named: HPE, Digital Realty, Equinix, Kao Data).",
             tag="confirmed", url="https://www.businesswire.com/news/home/20220711005319/en/Cadence-to-Acquire-Future-Facilities-A-Pioneer-in-Data-Center-Digital-Twins"),
        dict(name="Schneider Electric and ETAP", models="Electrical twin from grid to chip: design studies, what-if, real-time tracking. EcoStruxure IT Design CFD for room airflow.",
             tag="reported", url="https://www.se.com/us/en/product-range/61858-ecostruxure-it-design-cfd"),
        dict(name="Siemens Simcenter (Amesim)", models="1D system simulation of liquid loops, CDUs, chillers, dry coolers and storage, with redundancy and failure cases; grid-to-island transitions; control code in the loop. Not fine airflow.",
             tag="confirmed", url="https://www.siemens.com/en-us/company/insights/us-stories/siemens-delivers-nvidia-dsx-infrastructure-ai-factory/"),
        dict(name="Jacobs", models="Modular gigawatt reference design with compute, power, cooling, airflow, water and site simulations; offered from planning through virtual commissioning and operations.",
             tag="confirmed", url="https://nvidianews.nvidia.com/news/nvidia-releases-vera-rubin-dsx-ai-factory-reference-design-and-omniverse-dsx-digital-twin-blueprint-with-broad-industry-support"),
        dict(name="Vertiv, AVEVA", models="Vertiv supplies 3D equipment models and prefabricated reference designs; AVEVA an operations twin of UPS, switchgear, generators, chillers and CDUs.",
             tag="vendor claim", url="https://www.aveva.com/en/about/news/press-releases/2026/aveva-develops-a-new-lifecycle-digital-twin-architecture-that-delivers-in"),
    ],
    limits=[
        "No public case was found of a digital twin changing a cooling, layout or redundancy decision for an AI hall. Published claims are about lower risk and faster delivery, mostly without figures.",
        "Calibration is the weak point: uncalibrated CFD can be off by about 5 C, and one academic group found CFD accuracy short of what online twins need (arXiv 2001.10681).",
        "The NVIDIA and Schneider pilot at Nscale's Sines campus has no published comparison of predicted against measured performance.",
        "Microsoft, Meta and Digital Realty have published no digital-twin outcomes that this research could find.",
    ],
    this_project=dict(
        does=["Parametric 3D geometry of three reference designs, exported to glTF and OpenUSD (the format the DSX blueprint uses)",
              "Bill of materials with prices and a raw-material-to-hall supply chain, each line tagged by confidence",
              "Power-train load flow, fault level and ride-through screening (pandapower)",
              "ISO 9613-2 site noise screening with siting distances",
              "A lumped energy model of the cooling loops in the viewer"],
        next=["A hydraulic and thermal model of the liquid loops: CDU and manifold flow, a CDU failure, approach temperatures",
              "Transient power studies: AI load steps against UPS, generator and battery; protection coordination and arc flash",
              "A construction schedule driven by the equipment lead times already in the supply chain data",
              "A single-failure table and stranded-capacity ledger across the three twins",
              "A way to import measurements and mark each result as confirmed, estimated or simulated"]),
)

out = dict(meta=src["meta"], options=opts, twins=TWINS, practice=PRACTICE)
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
open(os.path.join(ROOT, "data", "cooling.js"), "w").write("window.COOLING = " + json.dumps(out, separators=(",", ":")) + ";\n")
print("wrote data/cooling.js: %d options, %d with supply chain" % (len(opts), sum(1 for o in opts if o.get("supply_chain"))))
