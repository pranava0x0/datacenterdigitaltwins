#!/usr/bin/env python3
"""Modular twin: Vertiv OneCore 12.5, Reference Design 1 (12.5 MW, prefabricated hybrid build, GB200 NVL72).

Basis: Vertiv OneCore brochure, read in full (research/raw/34d-vertiv-onecore-text.txt): building-block descriptions (pp5-10),
design specification table (p12) and the Reference Design 1 rendering (p14).

Confirmed by the brochure: 12.5 MW nominal IT; one data hall; 236 racks, 80 of them GB200 compute racks; 80% liquid / 20% air;
MV 24 kV; 400/415/480 V; chilled water with a separate liquid-cooling circuit; FIZ chillers for the air share and CoolLoop Trim
Coolers for the liquid share; perimeter chilled-water units in the white space; CoolChip CDU1350 (SFN N+1 CDU); PG25 stainless
secondary network; 4N/3 (4 to make 3) electrical redundancy, compute racks 4N/3 and network/storage 2N; primary fluid network
concurrently maintainable; 3 minutes thermal and 5 minutes electrical backup; site area 6,600 m2 (71,100 ft2); not phased.
Building blocks (confirmed as a list, not counted): a steel or concrete shell, Vertiv Power Modules (UPS, batteries, LV
switchboards, cooling, fire, access; MV and transformer optional) or Power Skids and MV Skids, cooling modules and skids
(perimeter units, CDUs, primary and secondary piping), SmartRun overhead superstructure (busway, piping, trays, containment;
"up to seven times" faster to install), Hydro modules, heat rejection, Service Modules (busway connections, RPPs, 480/415 V
step-down transformers, cooling, fire suppression, escape routes) and auxiliary modules (meet-me room, NOC, offices).
Estimated here: every count the brochure leaves out (power modules, cooling skids, CDUs, perimeter units, Trim Coolers, FIZ
chillers), all dimensions, the hall arrangement, rack power split (132 kW GB200 racks, 12.4 kW others), transformers and
generators, tank volumes and the site layout. The counts of power modules, cooling skids and heat-rejection units follow
the Reference Design 1 rendering roughly.

Run:  python3 twins/vertiv-onecore-12p5/design.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from twinlib import Twin  # noqa: E402
from blocks import define_rack_types, nvl72_rack  # noqa: E402
from prefab import crane, define_prefab_types, finish, module, roof_fans, truck  # noqa: E402

P = dict(
    compute=80, others=156, compute_kw=132.0, other_kw=12.4, power_modules=8, pm_ups_kw=2100, cooling_skids=6,
    cdus=9, perimeter_units=12, trim_coolers=5, trim_kw=2500, fiz_chillers=3, fiz_kw=1300,
    pm_l=12.2, pm_w=3.6, pm_h=3.4, hot_aisle=1.8, cold_aisle=1.8,
)
OVERRIDE = os.path.join(HERE, "params.json")
if os.path.exists(OVERRIDE):
    P.update(json.load(open(OVERRIDE)))
IT_KW = round(P["compute"] * P["compute_kw"] + P["others"] * P["other_kw"])

t = Twin("vertiv-onecore-12p5", "Vertiv OneCore 12.5: prefabricated hybrid-built AI hall, %s kW IT" % format(IT_KW, ","), meta=dict(
    subtitle="80 GB200 NVL72 compute racks and 156 network and storage racks in one hall: a steel shell fitted with factory-built "
             "Vertiv Power Modules, cooling skids, SmartRun overhead superstructure, Service and auxiliary modules, and Trim Cooler / "
             "FIZ heat rejection. Basis: Vertiv OneCore Reference Design 1. Counts and dimensions of the blocks are estimates.",
    params=P,
    flythrough=["site", "modules", "building", "hall", "aisle", "rack", "cooling", "delivery", "yard", "site"],
    layer_shots=[dict(name="layer-power", cam="building", layers=["site", "power"]),
                 dict(name="layer-cooling", cam="building", layers=["site", "liquid", "air"])],
    modular=dict(
        approach="Hybrid build: a steel shell (by Vertiv or the general contractor) fitted with factory-built blocks that slide in on skids or sit outdoors.",
        phasing="Reference Design 1 is built in one phase (confirmed: 'Deployment in phases: No'); the brochure's larger designs add compute halls around a fixed core.",
        modules=[
            dict(kind="Vertiv Power Module (UPS, Li-ion, LV switchboards, cooling, fire)", count=P["power_modules"], confidence="estimate", size="about 12.2 x 3.6 x 3.4 m (estimate)"),
            dict(kind="MV skid (RMU and MV/LV transformer)", count=P["power_modules"], confidence="estimate", size="about 6 x 3 m (estimate)"),
            dict(kind="Cooling skid (CDUs, perimeter units, PFN and SFN piping)", count=P["cooling_skids"], confidence="estimate", size="about 6.6 x 5.4 m (estimate)"),
            dict(kind="SmartRun superstructure (busway, piping, trays, containment)", count=12, confidence="estimate", size="one per hot-aisle pair"),
            dict(kind="Service Module and auxiliary modules", count=4, confidence="estimate", size="about 12 x 3.6 m (estimate)"),
        ],
    ),
))

C, R, E = "confirmed", "reported", "estimate"
d = t.deftype
d("ground", "Site ground", "site", (0.60, 0.64, 0.56), nopick=1)
d("paving", "Paved yard", "site", (0.46, 0.47, 0.48), nopick=1)
d("pad", "Equipment pad (concrete)", "site", (0.72, 0.72, 0.70), nopick=1)
d("fence", "Perimeter security fence", "site", (0.25, 0.27, 0.30), alpha=0.35, bom="security-access", spec="site area 6,600 m2 (confirmed); fence line an estimate", confidence=C)
define_prefab_types(t)
d("slab", "Floor slab", "structure", (0.78, 0.78, 0.76), nopick=1)
d("wall", "OneCore steel building shell", "structure", (0.72, 0.75, 0.79), alpha=0.14,
  spec="prefabricated steel or concrete shell, by Vertiv or the GC (confirmed option); 34 x 44 x 9 m is an estimate", confidence=C)
d("partition", "Interior partition", "structure", (0.75, 0.78, 0.82), alpha=0.12, nopick=1)
d("zone_hall", "Data hall floor", "structure", (0.84, 0.85, 0.86), spec="one hall (confirmed); area an estimate", confidence=C)
d("zone_mech", "Mechanical corridor (cooling skids)", "structure", (0.70, 0.80, 0.86), nopick=1)
define_rack_types(t, "GB200 NVL72 compute rack (drawn with the GB300 NVL72 block)", "80 racks (confirmed); 132 kW each is an estimate")
d("suprack", "Network and storage rack", "network", (0.33, 0.22, 0.50),
  spec="156 (confirmed: 236 racks, 80 compute); 2N feed (confirmed); 12.4 kW average derived so the hall totals 12.5 MW", unit_kw=12.4, confidence=C)
d("smartrun", "Vertiv SmartRun superstructure", "air", (0.88, 0.62, 0.12), alpha=0.85,
  spec="factory-built overhead frame: PowerBar track busway, SFN piping and branch valves, network and fibre trays, hot-aisle containment (confirmed contents); "
       "one per hot-aisle pair and member sizes are estimates", confidence=C)
d("containment", "Hot aisle containment (SmartRun)", "air", (0.95, 0.75, 0.72), alpha=0.22, confidence=C)
d("busway", "Vertiv PowerBar track busway", "power", (0.82, 0.40, 0.10), bom="busway-tapoff", spec="four per compute row (4N/3), two per support row (2N); topology confirmed", confidence=C)
d("pmod", "Vertiv Power Module", "power", (0.95, 0.45, 0.12), bom="lv-switchgear",
  spec="factory-built enclosure: UPS and batteries, LV switchboards, cooling, fire detection and suppression, access control (confirmed contents); "
       "eight of about 2.1 MW, two per 4N/3 path, and the 12.2 x 3.6 m size are estimates", unit_kw=2100, confidence=E)
d("ups", "UPS (in the Power Module)", "power", (0.86, 0.62, 0.22), bom="ups-1000kva", spec="type and count not given; drawn as two bands per module", confidence=E)
d("battery", "Battery cabinets (in the Power Module)", "power", (0.55, 0.60, 0.25), bom="ups-battery-strings", spec="5 minutes (confirmed)", confidence=C)
d("xfmr", "Vertiv MV skid: RMU and 24 kV / 480 V transformer, 2.5 MVA", "power", (0.42, 0.52, 0.44), bom="padmount-transformers",
  spec="MV 24 kV confirmed; one skid per Power Module and 2.5 MVA are estimates", confidence=E)
d("gen", "Diesel generator, 2.5 MW", "power", (0.88, 0.74, 0.16), bom="diesel-gensets-2p5mw", spec="not in the brochure; one per Power Module is an estimate", unit_kw=2500, confidence=E)
d("svcmod", "Vertiv Service Module", "structure", (0.62, 0.64, 0.66),
  spec="busway connections, RPPs, 480/415 V step-down transformers, cooling, fire suppression, escape routes (confirmed contents); count and size estimates", confidence=C)
d("auxmod", "Auxiliary module (meet-me room, NOC, offices)", "structure", (0.86, 0.84, 0.78), spec="optional (confirmed); count and size estimates", confidence=C)
d("coolskid", "Vertiv cooling skid", "liquid", (0.60, 0.70, 0.78), alpha=0.35,
  spec="manufactured frame with perimeter units, CDUs and primary and secondary piping that slides into the shell (confirmed); six of 6.6 x 5.4 m is an estimate", confidence=C)
d("cdu", "Vertiv CoolChip CDU1350", "liquid", (0.62, 0.72, 0.82), bom="cdu-inrow-1350kw",
  spec="CDU1350 with N+1 (confirmed); nine (8+1) for about 10 MW of liquid load is an estimate; 2122 x 900 x 1243 mm (Vertiv datasheet)", confidence=C)
d("crah", "Vertiv perimeter chilled-water unit", "air", (0.42, 0.72, 0.70), bom="crah-fan-wall", spec="perimeter CW (confirmed for RD1); twelve for about 2.5 MW of air load is an estimate", confidence=C)
d("tcs_s", "Secondary fluid network, supply (PG25)", "liquid", (0.20, 0.52, 0.90), shape="cyl", role="supply", confidence=C)
d("tcs_r", "Secondary fluid network, return", "liquid", (0.92, 0.40, 0.20), shape="cyl", role="return", confidence=C)
d("ht_s", "Primary fluid network (liquid), supply", "liquid", (0.10, 0.45, 0.62), shape="cyl", confidence=C)
d("ht_r", "Primary fluid network (liquid), return", "liquid", (0.78, 0.36, 0.18), shape="cyl", confidence=C)
d("chw_s", "Primary fluid network (air), supply", "liquid", (0.10, 0.33, 0.70), shape="cyl", confidence=C)
d("chw_r", "Primary fluid network (air), return", "liquid", (0.80, 0.28, 0.15), shape="cyl", confidence=C)
d("chiller", "Vertiv CoolLoop Trim Cooler", "liquid", (0.80, 0.85, 0.90), bom="chiller-air-cooled-3mw",
  spec="liquid share (confirmed); five (4+1) of about 2.5 MW is an estimate", confidence=C)
d("fiz", "Vertiv Liebert FIZ free-cooling chiller", "liquid", (0.76, 0.82, 0.86), bom="chiller-air-cooled-3mw",
  spec="air share (confirmed); three (2+1) of about 1.3 MW is an estimate", confidence=C)
d("fan", "Fan", "liquid", (0.25, 0.27, 0.30), shape="cyl", nopick=1)
d("hydro", "Buffer tank", "liquid", (0.66, 0.70, 0.74), shape="cyl", bom="thermal-storage-water-tank",
  spec="3 minutes thermal backup (confirmed); one tank per heat-rejection unit and the volumes are estimates", confidence=C)
d("hydromod", "Vertiv Hydro module (pumps, water treatment)", "liquid", (0.60, 0.66, 0.70), spec="manufactured module (confirmed block); size and position estimates", confidence=C)

# ---------------------------------------------------------------- shell: hall (x 0..25) and mechanical corridor (x 25..34)
BX1, BZ1, BH = 34.0, 44.0, 9.0
HX1 = 25.0
RW, RD = 0.6, 1.2
t.box0("ground", -70, -0.30, -40, 190, 0.28, 125)
FX0, FZ0, FX1, FZ1 = -58.0, -30.0, 104.0, 76.0
for x, z, sx, sz in ((FX0, FZ0, FX1 - FX0, 0.06), (FX0, FZ1, FX1 - FX0, 0.06), (FX0, FZ0, 0.06, FZ1 - FZ0), (FX1, FZ0, 0.06, FZ1 - FZ0)):
    t.box0("fence", x, 0, z, sx, 2.6, sz)
t.box0("paving", -46, -0.02, -2, 45, 0.03, 48)
t.box0("paving", 36, -0.02, -2, 50, 0.03, 48)
t.box0("slab", 0, 0.0, 0, BX1, 0.06, BZ1)
t.box0("zone_hall", 0.3, 0.06, 2.0, HX1 - 0.3, 0.01, BZ1 - 4.0)
t.box0("zone_mech", HX1, 0.06, 0.3, BX1 - HX1 - 0.3, 0.01, BZ1 - 0.6)
for (x, z, sx, sz) in [(0, 0, BX1, 0.25), (0, BZ1 - 0.25, BX1, 0.25), (0, 0, 0.25, BZ1), (BX1 - 0.25, 0, 0.25, BZ1)]:
    t.box0("wall", x, 0, z, sx, BH, sz)
t.box0("partition", HX1, 0, 0.25, 0.12, 5.5, BZ1 - 0.5)

# ---------------------------------------------------------------- hall: two columns of six hot-aisle pairs, rows run east-west
COLS = (2.6, 13.6)                                                  # west end of each column's rows
PAIR = 2 * RD + P["hot_aisle"]
n_c = n_s = 0
pair_i = 0
for col, x0 in enumerate(COLS):
    for k in range(6):
        z0 = 3.6 + k * (PAIR + P["cold_aisle"])
        compute_pair = pair_i < 8
        pair_i += 1
        hz0, hz1 = z0 + RD, z0 + RD + P["hot_aisle"]
        for r_i, (zc, f) in enumerate(((z0 + RD / 2, -1), (hz1 + RD / 2, +1))):
            is_c = compute_pair and r_i == 0
            tag = "Column %d, pair %d, row %s" % (col + 1, k + 1, "AB"[r_i])
            rear = zc - f * RD / 2
            for n in range(10):
                xc = x0 + n * RW + RW / 2
                if is_c:
                    n_c += 1
                    g = "%s, GB200 NVL72 rack %d" % (tag, n + 1)
                    nvl72_rack(t, xc, zc, f, g, RW, RD, 2.294)
                    t.pipe("tcs_s", (xc - 0.21, 2.45, rear + f * 0.08), (xc - 0.21, 2.45, (hz0 + hz1) / 2 - 0.25), 0.05, group=g)
                    t.pipe("tcs_r", (xc + 0.21, 2.55, rear + f * 0.22), (xc + 0.21, 2.55, (hz0 + hz1) / 2 + 0.25), 0.05, group=g)
                elif n_s < P["others"]:
                    n_s += 1
                    t.box0("suprack", xc - RW / 2 + 0.02, 0.07, zc - RD / 2 + 0.03, RW - 0.04, 2.19, RD - 0.06, group="%s, rack %d" % (tag, n + 1))
            for j in range(4 if is_c else 2):
                t.box("busway", x0 + 3.0, 2.86, zc + f * (-0.3 + j * 0.2), 6.0, 0.14, 0.11, group=tag + ", busway %d" % (j + 1))
        g = "SmartRun superstructure, column %d pair %d" % (col + 1, k + 1)
        t.box0("containment", x0, 2.35, hz0, 6.0, 2.2, hz1 - hz0, group=g)
        for xx in (x0 - 0.1, x0 + 3.0, x0 + 6.0):
            for zz in (z0 - 0.05, z0 + PAIR - 0.05):
                t.box0("smartrun", xx, 0.07, zz, 0.1, 3.2, 0.1, group=g)
            t.box0("smartrun", xx, 3.15, z0 - 0.05, 0.1, 0.12, PAIR + 0.1, group=g)
        for zz in (z0 - 0.05, z0 + PAIR - 0.05):
            t.box0("smartrun", x0 - 0.1, 3.15, zz, 6.2, 0.12, 0.1, group=g)
        if compute_pair:
            hzc = (hz0 + hz1) / 2
            t.pipe("tcs_s", (x0, 2.45, hzc - 0.25), (HX1 + 1.0, 2.45, hzc - 0.25), 0.14, group=g)
            t.pipe("tcs_r", (x0, 2.55, hzc + 0.25), (HX1 + 1.0, 2.55, hzc + 0.25), 0.14, group=g)

# ---------------------------------------------------------------- mechanical corridor: six cooling skids, CDUs and perimeter units
SK_L = (BZ1 - 1.0) / P["cooling_skids"]
cdu_left, crah_left = P["cdus"], P["perimeter_units"]
for i in range(P["cooling_skids"]):
    z0 = 0.5 + i * SK_L
    g = "Cooling skid %d" % (i + 1)
    t.box0("skid", HX1 + 0.4, 0.06, z0 + 0.1, 8.2, 0.2, SK_L - 0.2, group=g)
    t.box0("coolskid", HX1 + 0.4, 0.26, z0 + 0.1, 8.2, 3.6, SK_L - 0.2, group=g)
    nc = 2 if i < P["cdus"] - P["cooling_skids"] else 1
    for c in range(nc):
        if cdu_left == 0:
            break
        cdu_left -= 1
        cz = z0 + 0.8 + c * 3.4
        t.box0("cdu", HX1 + 4.0, 0.26, cz, 1.243, 2.122, 0.9, group=g + ", CDU %d" % (c + 1))
        t.pipe("ht_s", (HX1 + 5.4, 2.4, cz + 0.3), (HX1 + 5.4, 4.6, cz + 0.3), 0.12, group=g)
        t.pipe("ht_r", (HX1 + 5.8, 2.4, cz + 0.6), (HX1 + 5.8, 4.9, cz + 0.6), 0.12, group=g)
    for c in range(2):
        if crah_left == 0:
            break
        crah_left -= 1
        cz = z0 + 0.6 + c * (SK_L / 2)
        t.box0("crah", HX1 + 0.6, 0.26, cz, 0.9, 2.0, 2.4, group=g + ", perimeter unit %d" % (c + 1))
        t.pipe("chw_s", (HX1 + 1.0, 2.26, cz + 1.2), (HX1 + 1.0, 4.0, cz + 1.2), 0.1, group=g)
t.pipe("tcs_s", (HX1 + 1.0, 2.45, 3.0), (HX1 + 1.0, 2.45, BZ1 - 3.0), 0.24)
t.pipe("tcs_r", (HX1 + 1.4, 2.55, 3.0), (HX1 + 1.4, 2.55, BZ1 - 3.0), 0.24)
for key, x, y in (("ht_s", HX1 + 5.4, 4.6), ("ht_r", HX1 + 5.8, 4.9)):
    t.pipe(key, (x, y, 1.0), (x, y, BZ1 - 1.0), 0.32)
    t.pipe(key, (x, y, BZ1 / 2), (40.0 + (0.6 if key == "ht_r" else 0), y, BZ1 / 2), 0.32)
t.pipe("chw_s", (HX1 + 1.0, 4.0, 1.0), (HX1 + 1.0, 4.0, BZ1 - 1.0), 0.2)
t.pipe("chw_s", (HX1 + 1.0, 4.0, 2.0), (40.0, 4.0, 2.0), 0.2)

# ---------------------------------------------------------------- Power Modules, MV skids and generators on the west side
PL, PWD, PH = P["pm_l"], P["pm_w"], P["pm_h"]
for i in range(P["power_modules"]):
    z0 = 1.0 + i * 5.3
    path = "ABCD"[i // 2]
    unit = "Power Module %s%d" % (path, i % 2 + 1)
    name = "Power path %s: Power Modules %s1 and %s2" % (path, path, path)   # one group per path, so the power study colours both modules
    t.box0("pad", -PL - 2.4, 0.0, z0 - 0.4, PL + 0.8, 0.15, PWD + 0.8)
    module(t, "pmod", -PL - 2.0, z0, PL, PWD, PH, name, doors=3)
    for u in range(2):
        t.box0("ups", -PL - 1.0 + u * 3.0, 0.5, z0 + PWD - 0.06, 2.4, 2.0, 0.1, group=name)
    for b in range(3):
        t.box0("battery", -7.0 + b * 1.4, 0.5, z0 + PWD - 0.06, 1.2, 2.0, 0.1, group=name)
    roof_fans(t, "fan", -PL - 1.6, z0 + 0.4, PL - 0.8, PWD - 0.8, PH, 3, 1, 0.8, name)
    t.box0("busway", -2.0, 3.0, z0 + 1.6, 2.0, 0.2, 0.4, group=unit + " feeder")
    t.box0("pad", -PL - 7.6, 0.0, z0 - 0.3, 4.6, 0.15, 3.6)
    t.box0("xfmr", -PL - 7.2, 0.15, z0, 3.8, 2.4, 3.0, group=unit + " MV skid")
    t.box0("pad", -PL - 22.4, 0.0, z0 - 0.4, 13.8, 0.15, 4.0)
    t.box0("gen", -PL - 22.0, 0.15, z0, 12.8, 3.6, 3.2, group=unit + " generator")

# ---------------------------------------------------------------- Service and auxiliary modules north of the shell
for i, (key, label) in enumerate((("svcmod", "Service Module 1"), ("svcmod", "Service Module 2"), ("auxmod", "Auxiliary module: meet-me room and NOC"), ("auxmod", "Auxiliary module: offices and staging"))):
    module(t, key, 1.0 + i * 8.2, BZ1 + 1.0, 7.6, 3.6, 3.4, label, doors=1)

# ---------------------------------------------------------------- heat rejection east: Trim Coolers, FIZ chillers, hydro module
units = [("chiller", "Trim Cooler %d" % (i + 1)) for i in range(P["trim_coolers"])] + [("fiz", "FIZ chiller %d" % (i + 1)) for i in range(P["fiz_chillers"])]
for i, (key, g) in enumerate(units):
    z = -1.0 + i * 5.6
    x = 46.0
    t.box0("pad", x - 0.5, 0.0, z - 0.4, 13.0, 0.15, 3.2)
    t.box0(key, x, 0.15, z, 12.0, 2.6, 2.4, group=g)
    for a in range(6):
        for b in range(2):
            t.cyl("fan", x + 1.0 + a * 2.0, 2.85, z + 0.6 + b * 1.2, 1.0, 0.2, group=g)
    t.cyl("hydro", x - 2.6, 2.3, z + 1.2, 1.2, 4.0, group=g + " buffer tank")
    ks, kr = ("ht_s", "ht_r") if key == "chiller" else ("chw_s", "chw_r")
    t.pipe(ks, (40.0, 4.6 if key == "chiller" else 4.0, z + 0.8), (x, 4.6 if key == "chiller" else 4.0, z + 0.8), 0.16, group=g)
t.pipe("ht_s", (40.0, 4.6, -0.2), (40.0, 4.6, 22.0), 0.3)
t.pipe("ht_r", (40.6, 4.9, -0.2), (40.6, 4.9, 22.0), 0.3)
t.pipe("chw_s", (40.0, 4.0, 2.0), (40.0, 4.0, 40.0), 0.2)
module(t, "hydromod", 62.0, 30.0, 12.0, 3.6, 3.2, "Vertiv Hydro module (pumps, water treatment)", doors=2)

# ---------------------------------------------------------------- delivery
t.box0("paving", -46, -0.02, -26, 40, 0.03, 12)
truck(t, -44.0, -22.0, 16.0, "Delivery: Power Module on a lowboy trailer", ("Power Module", PL, PWD * 0.7, PH * 0.9))
truck(t, -44.0, -18.0, 12.0, "Delivery: SmartRun frames on a flatbed", ("SmartRun", 6.0, 2.0, 1.2))
crane(t, -18.0, -20.0, 30.0, "Mobile crane for setting modules")

# ---------------------------------------------------------------- cameras
t.camera("site", (130, 80, -80), (20, 0, 22), "Whole site")
t.camera("modules", (-6, 20, -24), (-10, 1.5, 12), "Power Modules, MV skids and generators")
t.camera("building", (16, 60, -30), (16, 0, 22), "Shell cutaway")
t.camera("hall", (12, 10, -3), (12, 1.0, 16), "Data hall")
t.camera("aisle", (COLS[0] - 1.5, 1.9, 3.6 + RD + P["hot_aisle"] / 2), (COLS[0] + 6, 1.4, 3.6 + RD + P["hot_aisle"] / 2), "Hot aisle under SmartRun")
t.camera("rack", (COLS[0] + 0.5, 1.8, 0.8), (COLS[0] + 3.0, 1.2, 4.0), "GB200 NVL72 racks")
t.camera("cooling", (HX1 - 3.0, 5.5, -3.0), (HX1 + 4.0, 1.2, 10.0), "Cooling skids in the mechanical corridor")
t.camera("delivery", (-8, 14, -38), (-34, 2, -20), "Module delivery and crane")
t.camera("yard", (78, 22, -20), (52, 2, 18), "Trim Coolers and FIZ chillers")
t.camera("plan", (20, 170, 22), (20, 0, 23), "Plan view")

stats = finish(t, ROOT, HERE)
c = t.counts()
print("wrote twin:", stats, "| compute racks:", c["compute"] // 18, "| other racks:", c["suprack"], "| CDUs:", c["cdu"],
      "| perimeter units:", c["crah"], "| power modules:", c["pmod"], "| IT kW: %d" % IT_KW)
