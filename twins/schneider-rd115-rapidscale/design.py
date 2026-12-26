#!/usr/bin/env python3
"""Modular twin: Schneider Electric RapidScale Modular Data Center, Reference Design 115 (NVIDIA Vera Rubin NVL72).

Basis: RD115 Revision 0 datasheet (10-20 MW, Tier III, ANSI), read in full (research/raw/34e-rd115-datasheet-text.txt).
One deployment unit (DU) with four scalable units: four 1,008-GPU Vera Rubin NVL72 clusters (56 AI racks) and a pod of
32 networking racks in one hall, built from prefabricated RapidScale systems: powertrains, skidded CDUs and IT pods.

Confirmed by the datasheet: 56 AI racks (227 kW Max-P, about 188 kW Max-Q), 8 each of 15 kW N/S, 15 kW SMN, 35 kW CME and
45 kW CIN network racks; IT load 10,414 to 11,408 kW; 13,250 kW facility peak; four 3.75 MW IT powertrains (3+1
distributed redundant), each a 5,000 A / 65 kA QED-2 switchboard, three 1,250 kW Galaxy VXL UPS (5 min) and a distribution
section; two 2.5 MW mechanical powertrains (2N, 2,500 A / 42 kA) with a 750 kW cooling UPS in 2N (Dallas case); four 1,600 A RPPs per AI row
(A to D), eight 100 A feeds per AI rack; 3+1 110 kW power shelves per AI rack; two 500 kVA PDUs and eight RPPs for the
network pod; four FWCV fan walls (N+1); skidded Motivair MCDUs (N+1; six in the text and diagram, "6 out of 8" in the
operating-state table); two XCAF chillers (1 of 2 needed); Guntner GFD adiabatic fluid coolers; 5 minutes of thermal
storage; loop temperatures; IT floor 5,486 ft2, white space 15,756 ft2, utilities 17,762 ft2, DU total 33,518 ft2.
Estimated here: everything the datasheet leaves to its engineering package (dimensions, schematics, equipment list):
module sizes, building shape, row and room positions beyond the published hall diagram, transformers and generators
(not in the datasheet), fluid-cooler count, tank volumes, pipe and cable routing, and the second (future) deployment unit.

Run:  python3 twins/schneider-rd115-rapidscale/design.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from twinlib import Twin  # noqa: E402
from blocks import VR_RACK_LAYOUT, define_rack_types  # noqa: E402
from prefab import crane, define_prefab_types, finish, ghost, module, rack_facing_x, roof_fans, truck  # noqa: E402

P = dict(
    ai_racks=56, ai_kw_maxp=227.0, ai_kw_maxq=188.0, net_kw=880.0, rows=8, ai_per_row=7,
    it_trains=4, train_mw=3.75, ups_per_train=3, ups_kw=1250, mech_trains=2, mech_mw=2.5, mech_ups_kw=750,
    fan_walls=4, cdus=6, cdu_kw=2500, chillers=2, chiller_kw=1600, fluid_coolers=11, fluid_cooler_kw=1100,
    hot_aisle=1.83, cold_aisle=1.8, module_l=14.0, module_w=3.6, module_h=3.6, future_du=1,
)
OVERRIDE = os.path.join(HERE, "params.json")
if os.path.exists(OVERRIDE):
    P.update(json.load(open(OVERRIDE)))
IT_KW_MAXQ = round(P["ai_racks"] * P["ai_kw_maxq"] + P["net_kw"])

t = Twin("schneider-rd115-rapidscale", "Schneider RD115 RapidScale: Vera Rubin NVL72 modular hall, 10,414 to 11,408 kW IT", meta=dict(
    subtitle="56 Vera Rubin NVL72 racks (4,032 GPUs) and 32 network racks in one hall, built from prefabricated RapidScale powertrains, "
             "skidded CDUs and IT pods. Basis: Schneider Electric Reference Design 115 (ANSI). Module sizes, building, yard, "
             "transformers, generators and the second deployment unit are estimates.",
    params=P,
    flythrough=["site", "modules", "building", "hall", "aisle", "rack", "cdu", "delivery", "yard", "site"],
    layer_shots=[dict(name="layer-power", cam="building", layers=["site", "power"]),
                 dict(name="layer-cooling", cam="building", layers=["site", "liquid", "air"])],
    modular=dict(
        approach="Prefabricated systems in a conventional hall: RapidScale powertrains (enclosed, factory-tested power modules), "
                 "skidded CDUs, and RapidScale IT pods (containment frame, RPPs, cable support and TCS piping) built off site.",
        phasing="One deployment unit (DU) of four scalable units is the repeatable block; a second DU is shown as a future phase (estimate).",
        modules=[
            dict(kind="IT powertrain module, 3.75 MW", count=4, confidence="confirmed", size="about 14 x 3.6 x 3.6 m (estimate)"),
            dict(kind="Mechanical powertrain module, 2.5 MW", count=2, confidence="confirmed", size="about 14 x 3.6 x 3.6 m (estimate)"),
            dict(kind="Skidded Motivair MCDU", count=6, confidence="confirmed", size="about 3.0 x 1.6 x 2.4 m (estimate)"),
            dict(kind="RapidScale IT pod (hot-aisle frame with RPPs and piping)", count=4, confidence="confirmed", size="per hot aisle (layout from the datasheet)"),
        ],
    ),
))

C, R, E = "confirmed", "reported", "estimate"
d = t.deftype
d("ground", "Site ground", "site", (0.60, 0.64, 0.56), nopick=1)
d("paving", "Paved yard", "site", (0.46, 0.47, 0.48), nopick=1)
d("pad", "Equipment pad (concrete)", "site", (0.72, 0.72, 0.70), nopick=1)
d("fence", "Perimeter security fence", "site", (0.25, 0.27, 0.30), alpha=0.35, bom="security-access", spec="site boundary is an estimate", confidence=E)
d("slab", "Floor slab", "structure", (0.78, 0.78, 0.76), nopick=1)
d("wall", "Hall building (white space 15,756 ft2)", "structure", (0.72, 0.75, 0.79), alpha=0.14,
  spec="white-space area confirmed; 41 x 35.7 m proportions and 9 m height are estimates", confidence=C)
d("partition", "Interior partition", "structure", (0.75, 0.78, 0.82), alpha=0.12, nopick=1)
d("zone_hall", "IT floor, 5,486 ft2", "structure", (0.84, 0.85, 0.86), spec="area confirmed; outline from the hall diagram", confidence=C)
d("zone_mech", "CDU skid gallery", "structure", (0.70, 0.80, 0.86), nopick=1)
d("zone_supp", "Network electrical and support space", "structure", (0.88, 0.87, 0.84), nopick=1)
define_prefab_types(t)
define_rack_types(t, "NetShelter Open Architecture Rack MGX 1.2 (Vera Rubin NVL72)",
                  "56 racks, 227 kW at Max-P and about 188 kW at Max-Q (confirmed); drawn at the GB300 NVL72 frame size")
d("compute", "Compute tray: Vera Rubin superchips", "it", (0.20, 0.22, 0.25), bom="tray-integration-assembly",
  spec="18 per rack, 72 Rubin GPUs per rack (confirmed: 4,032 GPUs in 56 racks); tray contents reported", confidence=C)
d("pshelf", "NetShelter power shelf, 110 kW", "power", (0.93, 0.55, 0.08), bom="power-shelf-33kw",
  spec="3+1 per AI rack (confirmed); two 100 A feeds each", unit_kw=110, confidence=C)
d("netrack", "Network rack, MGX 1.1", "network", (0.33, 0.22, 0.50),
  spec="8 each: N/S 15 kW, SMN 15 kW, CME nodes 35 kW, CIN 45 kW (liquid cooled) - 880 kW in all (confirmed)", confidence=C)
d("vcm", "Blank or VCM position", "it", (0.30, 0.31, 0.33), nopick=1)
d("itpod", "RapidScale IT pod frame (prefabricated)", "air", (0.90, 0.68, 0.10), alpha=0.85,
  spec="factory-built frame per hot aisle: 6 ft ducted containment, RPP and cable support, TCS piping (confirmed); member sizes estimated", confidence=C)
d("containment", "Ducted hot aisle, 6 ft", "air", (0.95, 0.75, 0.72), alpha=0.22, spec="prefabricated, ducted to the ceiling plenum (confirmed)", confidence=C)
d("rpp", "Hyper Solutions high-density RPP, 1,600 A", "power", (0.74, 0.62, 0.42), bom="lv-switchgear",
  spec="four per AI row, A/B/C/D sides (confirmed); two at each row end is an estimate", confidence=C)
d("feed", "AI rack feeds (8 x 100 A per rack)", "power", (0.82, 0.40, 0.10), spec="count confirmed; routing an estimate", confidence=C)
d("tray", "Overhead cable tray", "power", (0.55, 0.55, 0.55), nopick=1)
d("pdu", "Galaxy PDU, 500 kVA (network pod)", "power", (0.74, 0.62, 0.42), bom="pdu-rpp-500kva", spec="two, feeding eight Galaxy RPPs (confirmed)", confidence=C)
d("ptmod", "RapidScale IT powertrain module, 3.75 MW", "power", (0.92, 0.93, 0.92), bom="lv-switchgear",
  spec="enclosed factory-built module: 5,000 A / 65 kA QED-2 switchboard, three 1,250 kW Galaxy VXL UPS (5 min) and a 5,000 A "
       "distribution section (contents confirmed); 3+1 distributed redundant; module size about 14 x 3.6 x 3.6 m is an estimate", unit_kw=3750, confidence=C)
d("mptmod", "RapidScale mechanical powertrain module, 2.5 MW", "power", (0.86, 0.88, 0.86), bom="lv-switchgear",
  spec="2,500 A / 42 kA switchboard, 2N (confirmed); size an estimate", unit_kw=2500, confidence=C)
d("ups", "Galaxy VXL UPS, 1,250 kW (inside the powertrain module)", "power", (0.86, 0.62, 0.22), bom="ups-1000kva",
  spec="three per IT powertrain (confirmed); drawn as a band on the module", unit_kw=1250, confidence=C)
d("mups", "Galaxy VXL cooling UPS, 750 kW (inside the mechanical module)", "power", (0.80, 0.58, 0.26), bom="facility-ups-240kva",
  spec="750 kW capacity, 2N redundancy, 5 minutes (Dallas case; 625 kW for San Francisco; confirmed): one unit per mechanical powertrain; feeds CDUs and pumps", unit_kw=750, confidence=C)
d("battery", "Li-ion battery cabinets (inside the module)", "power", (0.55, 0.60, 0.25), bom="ups-battery-strings", spec="5 minutes at rated load (confirmed); cabinet count an estimate", confidence=C)
d("xfmr", "MV/LV transformer, 3.75 MVA (IT)", "power", (0.42, 0.52, 0.44), bom="padmount-transformers", spec="not in the datasheet; one per IT powertrain, rated to the powertrain", confidence=E)
d("mxfmr", "MV/LV transformer, 2.5 MVA (mechanical)", "power", (0.42, 0.52, 0.44), bom="padmount-transformers", spec="not in the datasheet", confidence=E)
d("gen", "Diesel generator, 3.75 MW (IT)", "power", (0.88, 0.74, 0.16), bom="diesel-gensets-2p5mw",
  spec="distributed redundant on the IT bus (confirmed); one per IT powertrain and the rating are estimates", unit_kw=3750, confidence=E)
d("mgen", "Diesel generator, 2.5 MW (mechanical)", "power", (0.88, 0.74, 0.16), bom="diesel-gensets-2p5mw",
  spec="2N on the cooling bus (confirmed); rating an estimate", unit_kw=2500, confidence=E)
d("cdu", "RapidScale skidded Motivair MCDU (liquid-to-liquid)", "liquid", (0.62, 0.72, 0.82), bom="cdu-inrow-1350kw",
  spec="six, N+1 (text and diagram; the operating-state table says 6 of 8 active); up to 2.5 MW each (reported); skid size an estimate", confidence=C)
d("tcs_s", "TCS supply, 108 F (42 C)", "liquid", (0.20, 0.52, 0.90), shape="cyl", role="supply", spec="temperature confirmed; routing an estimate", confidence=C)
d("tcs_r", "TCS return, 126 F (52 C)", "liquid", (0.92, 0.40, 0.20), shape="cyl", role="return", confidence=C)
d("ht_s", "Fluid-cooler water supply, 100 F (38 C)", "liquid", (0.10, 0.45, 0.62), shape="cyl", spec="CDU primary loop", confidence=C)
d("ht_r", "Fluid-cooler water return, 118 F (48 C)", "liquid", (0.78, 0.36, 0.18), shape="cyl", confidence=C)
d("chw_s", "Chilled water supply, 64 F (18 C)", "liquid", (0.10, 0.33, 0.70), shape="cyl", spec="to fan walls", confidence=C)
d("chw_r", "Chilled water return, 78 F (26 C)", "liquid", (0.80, 0.28, 0.15), shape="cyl", confidence=C)
d("fanwall", "Uniflair FWCV chilled-water fan wall", "air", (0.42, 0.72, 0.70), bom="crah-fan-wall", spec="four, N+1, 77 F supply air (confirmed); size an estimate", confidence=C)
d("chiller", "Uniflair XCAF free-cooling chiller", "liquid", (0.80, 0.85, 0.90), bom="chiller-air-cooled-3mw",
  spec="two, one needed (confirmed); about 1.6 MW each is an estimate", confidence=C)
d("drycooler", "Guntner GFD V-shape fluid cooler with adiabatic assist", "liquid", (0.74, 0.80, 0.78), bom="dry-adiabatic-coolers",
  spec="type confirmed; eleven of about 1.1 MW (10+1) is an estimate", confidence=E)
d("fan", "Fan", "liquid", (0.25, 0.27, 0.30), shape="cyl", nopick=1)
d("tank", "Thermal storage tank", "liquid", (0.70, 0.74, 0.78), shape="cyl", bom="thermal-storage-water-tank",
  spec="5 minutes ride-through (confirmed); volumes sized here from the loop temperature differences (estimate)", confidence=E)
d("pump", "Facility water pump", "liquid", (0.25, 0.50, 0.55), bom="primary-chw-pumps", spec="on the cooling UPS (confirmed); count an estimate", confidence=E)

# ---------------------------------------------------------------- envelope: white space 15,756 ft2 = 1,464 m2 -> 41 x 35.7 m
BX1, BZ1, BH = 41.0, 35.7, 9.0
RD, RW = 1.2, 0.6
PAIR = RD * 2 + P["hot_aisle"]
HX0 = 7.5
HX1 = HX0 + 4 * PAIR + 5 * P["cold_aisle"]                       # four hot-aisle pods and five cold aisles across
HZ0, HZ1 = 8.0, 27.0
t.box0("ground", -70, -0.30, -40, 190, 0.28, 140)
FX0, FZ0, FX1, FZ1 = -62.0, -30.0, 112.0, 92.0
for x, z, sx, sz in ((FX0, FZ0, FX1 - FX0, 0.06), (FX0, FZ1, FX1 - FX0, 0.06), (FX0, FZ0, 0.06, FZ1 - FZ0), (FX1, FZ0, 0.06, FZ1 - FZ0)):
    t.box0("fence", x, 0, z, sx, 2.6, sz)
t.box0("paving", -50, -0.02, -26, 48, 0.03, 64)
t.box0("paving", 43, -0.02, -2, 62, 0.03, 42)
t.box0("slab", 0, 0.0, 0, BX1, 0.06, BZ1)
t.box0("zone_hall", HX0, 0.06, HZ0, HX1 - HX0, 0.01, HZ1 - HZ0)
t.box0("zone_mech", 1.0, 0.06, 0.8, BX1 - 2.0, 0.01, 6.6)
t.box0("zone_supp", 1.0, 0.06, HZ1 + 0.6, BX1 - 2.0, 0.01, BZ1 - HZ1 - 1.4)
for (x, z, sx, sz) in [(0, 0, BX1, 0.25), (0, BZ1 - 0.25, BX1, 0.25), (0, 0, 0.25, BZ1), (BX1 - 0.25, 0, 0.25, BZ1)]:
    t.box0("wall", x, 0, z, sx, BH, sz)
for (x, z, sx, sz) in [(0.25, 7.4, BX1 - 0.5, 0.12), (0.25, HZ1 + 0.5, BX1 - 0.5, 0.12)]:
    t.box0("partition", x, 0, z, sx, 5.5, sz)

# ---------------------------------------------------------------- hall: 8 rows run north-south, AI pod north, network pod south
NET_KINDS = ["CIN network rack, 45 kW", "CME nodes rack, 35 kW", "N/S network rack, 15 kW", "SMN network rack, 15 kW"]
Z_RPP_N = HZ0 + 3.2                                               # RPP pair at the north end of each row
Z_AI0 = Z_RPP_N + 1.3                                             # first AI rack
Z_NET0 = Z_AI0 + 8 * RW + 1.4                                     # cross aisle between the pods
ROW_Z1 = Z_NET0 + 6 * RW + 1.3                                    # RPP pair at the south end
cdu_xs = []
for k in range(4):                                                # hot-aisle pod k: rows 2k (front west) and 2k+1 (front east)
    xa = HX0 + P["cold_aisle"] + k * (PAIR + P["cold_aisle"])
    hx0, hx1 = xa + RD, xa + RD + P["hot_aisle"]
    hxc = (hx0 + hx1) / 2
    cdu_xs.append(hxc)
    for r_i, (xc, f) in enumerate(((xa + RD / 2, -1), (hx1 + RD / 2, +1))):
        rn = 2 * k + r_i + 1
        tag = "Row %d" % rn
        rear = xc - f * RD / 2
        for j, zz in enumerate((Z_RPP_N - 1.2, ROW_Z1 - 1.2)):
            for q in range(2):
                t.box0("rpp", xc - 0.4, 0.07, zz + q * 0.6, 0.8, 2.1, 0.58, group="%s, RPP %s" % (tag, ("AB", "CD")[j]))
        for n in range(8):                                        # 7 AI racks and one VCM/blank position
            zc = Z_AI0 + n * RW + RW / 2
            if n == 7:
                t.box0("vcm", xc - RD / 2 + 0.03, 0.07, zc - RW / 2 + 0.02, RD - 0.06, 2.2, RW - 0.04, group=tag + ", VCM position")
            # AI racks are drawn by rack_facing_x() below, rotated to face along X
        for n in range(6):
            zc = Z_NET0 + n * RW + RW / 2
            if n >= 4:
                t.box0("vcm", xc - RD / 2 + 0.03, 0.07, zc - RW / 2 + 0.02, RD - 0.06, 2.2, RW - 0.04, group=tag + ", blank")
                continue
            t.box0("netrack", xc - RD / 2 + 0.03, 0.07, zc - RW / 2 + 0.02, RD - 0.06, 2.19, RW - 0.04, group="%s, %s" % (tag, NET_KINDS[n]))
    # IT pod frame over the hot aisle: posts, top rails and the containment duct
    g = "RapidScale IT pod %d" % (k + 1)
    t.box0("containment", hx0, 2.35, Z_RPP_N - 1.2, hx1 - hx0, 2.4, ROW_Z1 - Z_RPP_N + 1.2, group=g)
    for zz in (Z_RPP_N - 1.25, (Z_RPP_N + ROW_Z1) / 2, ROW_Z1 - 0.05):
        for xx in (hx0 - 0.05, hx1 - 0.05):
            t.box0("itpod", xx, 0.07, zz, 0.1, 3.0, 0.1, group=g)
        t.box0("itpod", xa, 2.98, zz, PAIR, 0.12, 0.1, group=g)
    for xx in (xa, hx0 - 0.05, hx1 - 0.05, xa + PAIR - 0.1):
        t.box0("itpod", xx, 2.98, Z_RPP_N - 1.25, 0.1, 0.12, ROW_Z1 - Z_RPP_N + 1.3, group=g)
    # TCS headers along the hot aisle (AI racks and CIN racks), down from the north cross-mains
    t.pipe("tcs_s", (hxc - 0.3, 2.62, HZ0 + 1.0), (hxc - 0.3, 2.62, Z_NET0 + RW), 0.16, group=g)
    t.pipe("tcs_r", (hxc + 0.3, 2.72, HZ0 + 1.4), (hxc + 0.3, 2.72, Z_NET0 + RW), 0.16, group=g)
    for x in (xa, hx1):                                           # cable tray over each row
        t.box0("tray", x + 0.3, 3.15, Z_RPP_N - 1.2, 0.6, 0.08, ROW_Z1 - Z_RPP_N + 1.2, group=g)


for k in range(4):
    xa = HX0 + P["cold_aisle"] + k * (PAIR + P["cold_aisle"])
    hx1 = xa + RD + P["hot_aisle"]
    hxc = xa + RD + P["hot_aisle"] / 2
    for r_i, (xc, f) in enumerate(((xa + RD / 2, -1), (hx1 + RD / 2, +1))):
        rn = 2 * k + r_i + 1
        rear = xc - f * RD / 2
        for n in range(7):
            zc = Z_AI0 + n * RW + RW / 2
            g = "Row %d, Vera Rubin NVL72 rack %d" % (rn, n + 1)
            rack_facing_x(t, xc, zc, f, g, RW, RD, 2.294, layout=VR_RACK_LAYOUT)
            t.pipe("tcs_s", (rear - f * 0.05, 2.45, zc - 0.21), (hxc - 0.3, 2.45, zc - 0.21), 0.05, group=g)
            t.pipe("tcs_r", (rear - f * 0.05, 2.55, zc + 0.21), (hxc + 0.3, 2.55, zc + 0.21), 0.05, group=g)
            for j in range(4):
                t.box("feed", xc, 3.0, zc - 0.21 + j * 0.14, 0.5, 0.05, 0.06, group=g)

# north cross-mains from the CDU gallery to each pod
t.pipe("tcs_s", (2.0, 3.6, HZ0 + 1.0), (cdu_xs[-1] - 0.3, 3.6, HZ0 + 1.0), 0.28)
t.pipe("tcs_r", (2.0, 3.9, HZ0 + 1.4), (cdu_xs[-1] + 0.3, 3.9, HZ0 + 1.4), 0.28)
for x in cdu_xs:
    t.pipe("tcs_s", (x - 0.3, 2.62, HZ0 + 1.0), (x - 0.3, 3.6, HZ0 + 1.0), 0.16)
    t.pipe("tcs_r", (x + 0.3, 2.72, HZ0 + 1.4), (x + 0.3, 3.9, HZ0 + 1.4), 0.16)

# fan walls: two on the north wall of the hall, two on the south (hall diagram)
for i, (x, z) in enumerate([(HX0 + 3.0, HZ0 + 0.2), (HX1 - 8.0, HZ0 + 0.2), (HX0 + 3.0, HZ1 - 1.2), (HX1 - 8.0, HZ1 - 1.2)]):
    g = "Fan wall %d" % (i + 1)
    t.box0("fanwall", x, 0.07, z, 5.0, 3.4, 1.0, group=g)
    t.pipe("chw_s", (x + 1.0, 3.47, z + 0.5), (x + 1.0, 4.6, z + 0.5), 0.12, group=g)
    t.pipe("chw_r", (x + 4.0, 3.47, z + 0.5), (x + 4.0, 4.9, z + 0.5), 0.12, group=g)
for z in (HZ0 + 0.7, HZ1 - 0.7):
    t.pipe("chw_s", (HX0 + 4.0, 4.6, z), (BX1 + 4.0, 4.6, z), 0.2)
    t.pipe("chw_r", (HX0 + 7.0, 4.9, z + 0.2), (BX1 + 4.6, 4.9, z + 0.2), 0.2)

# CDU skid gallery along the north wall: six skids, two pumps, cooling UPS
for i in range(P["cdus"]):
    x0 = 4.0 + i * 4.6
    g = "CDU skid %d" % (i + 1)
    t.box0("skid", x0 - 0.1, 0.06, 2.6, 3.2, 0.2, 1.8, group=g)
    t.box0("cdu", x0, 0.26, 2.7, 3.0, 2.2, 1.6, group=g)
    t.pipe("tcs_s", (x0 + 0.8, 2.46, 3.5), (x0 + 0.8, 3.6, 3.5), 0.14, group=g)
    t.pipe("tcs_r", (x0 + 2.2, 2.46, 3.5), (x0 + 2.2, 3.9, 3.5), 0.14, group=g)
    t.pipe("tcs_s", (x0 + 0.8, 3.6, 3.5), (x0 + 0.8, 3.6, HZ0 + 1.0), 0.14, group=g)
    t.pipe("tcs_r", (x0 + 2.2, 3.9, 3.5), (x0 + 2.2, 3.9, HZ0 + 1.4), 0.14, group=g)
    t.pipe("ht_s", (x0 + 1.2, 2.46, 2.9), (x0 + 1.2, 5.2, 2.9), 0.14, group=g)
    t.pipe("ht_r", (x0 + 1.8, 2.46, 2.9), (x0 + 1.8, 5.5, 2.9), 0.14, group=g)
t.pipe("ht_s", (5.0, 5.2, 2.9), (62.0, 5.2, 2.9), 0.34)
t.pipe("ht_r", (5.6, 5.5, 2.9), (62.6, 5.5, 2.9), 0.34)
for i in range(2):
    t.box0("pump", 32.5 + i * 3.0, 0.07, 1.4, 2.0, 1.1, 1.0, group="Facility water pump %d" % (i + 1))

# network pod power: two PDUs south of the hall
for i in range(2):
    t.box0("pdu", HX0 + 9.0 + i * 6.0, 0.07, HZ1 + 1.2, 2.0, 2.0, 1.0, group="Network PDU %s" % "AB"[i])

# ---------------------------------------------------------------- RapidScale powertrain modules in the west yard
ML, MW, MH = P["module_l"], P["module_w"], P["module_h"]
MX0 = -20.0
names = ["IT powertrain %s" % c for c in "ABCD"] + ["Mechanical powertrain %s" % c for c in "AB"]
for i, name in enumerate(names):
    z0 = 0.5 + i * 5.6
    mech = i >= 4
    t.box0("pad", MX0 - 0.4, 0.0, z0 - 0.4, ML + 0.8, 0.15, MW + 0.8)
    module(t, "mptmod" if mech else "ptmod", MX0, z0, ML, MW, MH, name + " module", doors=3)
    if mech:                                                     # one 750 kW cooling UPS per mechanical powertrain (2N)
        t.box0("mups", MX0 + 1.0, 0.5, z0 + MW - 0.06, 2.6, 2.0, 0.1, group=name + " module")
    if not mech:                                                 # UPS and batteries visible as bands on the south face
        for u in range(P["ups_per_train"]):
            t.box0("ups", MX0 + 1.0 + u * 2.6, 0.5, z0 + MW - 0.06, 2.2, 2.0, 0.1, group=name + " module")
        for b in range(3):
            t.box0("battery", MX0 + 9.0 + b * 1.4, 0.5, z0 + MW - 0.06, 1.2, 2.0, 0.1, group=name + " module")
    roof_fans(t, "fan", MX0 + 1, z0 + 0.4, ML - 2, MW - 0.8, MH, 3, 1, 0.8, name + " module")
    t.box0("tray", MX0 + ML, 3.0, z0 + 1.4, -MX0 - ML, 0.1, 0.8, group=name + " feeders")
    t.box0("pad", -27.0, 0.0, z0 - 0.3, 4.4, 0.15, 3.6)
    t.box0("mxfmr" if mech else "xfmr", -26.6, 0.15, z0, 3.4, 2.6, 3.0, group=name)
    t.box0("pad", -46.4, 0.0, z0 - 0.4, 16.0, 0.15, 4.4)
    t.box0("mgen" if mech else "gen", -46.0, 0.15, z0, 14.4 if not mech else 12.4, 4.0, 3.6 if not mech else 3.2, group=name)
t.box0("tray", -0.1, 3.0, 1.9, 0.2, 0.1, 5 * 5.6 + 0.8)

# ---------------------------------------------------------------- east yard: chillers, fluid coolers, tanks
for i in range(P["chillers"]):
    z = 22.0 + i * 5.0
    g = "Chiller %d" % (i + 1)
    t.box0("pad", 46.5, 0.0, z - 0.3, 12.6, 0.15, 3.0)
    t.box0("chiller", 47.0, 0.15, z, 11.6, 2.6, 2.3, group=g)
    for a in range(8):
        for b in range(2):
            t.cyl("fan", 47.9 + a * 1.35, 2.85, z + 0.6 + b * 1.1, 1.0, 0.2, group=g)
    t.pipe("chw_s", (BX1 + 4.0, 4.6, z + 0.8), (47.0, 4.6, z + 0.8), 0.2, group=g)
    t.pipe("chw_r", (BX1 + 4.6, 4.9, z + 1.5), (47.0, 4.9, z + 1.5), 0.2, group=g)
t.pipe("chw_s", (BX1 + 4.0, 4.6, HZ0 + 0.7), (BX1 + 4.0, 4.6, 27.8), 0.24)
t.pipe("chw_r", (BX1 + 4.6, 4.9, HZ0 + 0.9), (BX1 + 4.6, 4.9, 28.5), 0.24)
for i in range(P["fluid_coolers"]):
    col, row = divmod(i, 6)
    x, z = 64.0 + col * 15.0, -1.0 + row * 6.2
    g = "Fluid cooler %d" % (i + 1)
    t.box0("pad", x - 0.5, 0.0, z - 0.5, 13.0, 0.15, 3.4)
    t.box0("drycooler", x, 0.15, z, 12.0, 2.8, 2.4, group=g)
    for a in range(6):
        t.cyl("fan", x + 1.0 + a * 2.0, 3.05, z + 1.2, 1.6, 0.2, group=g)
    t.pipe("ht_s", (62.0, 5.2, z + 0.6), (x, 5.2, z + 0.6), 0.16, group=g)
    t.pipe("ht_r", (62.6, 5.5, z + 1.8), (x, 5.5, z + 1.8), 0.16, group=g)
t.pipe("ht_s", (62.0, 5.2, -0.4), (62.0, 5.2, 30.6), 0.3)
t.pipe("ht_r", (62.6, 5.5, 0.8), (62.6, 5.5, 31.8), 0.3)
# 5 minutes of storage: HT loop 10.5 MW x 300 s over 10 K -> about 79 m3; chilled loop 1.3 MW x 300 s over 7.8 K -> about 12 m3
for i, (m3, label, dia) in enumerate(((79.0, "fluid-cooler loop", 4.2), (12.0, "chilled-water loop", 2.4))):
    h = m3 / (3.1416 * dia * dia / 4)
    t.cyl("tank", 48.0 + i * 6.0, h / 2, 34.0, dia, h, group="Thermal storage, %s (about %d m3, estimate)" % (label, m3))

# ---------------------------------------------------------------- delivery and the next deployment unit
t.box0("paving", -50, -0.02, -26, 30, 0.03, 10)
truck(t, -48.0, -22.0, 18.0, "Delivery: powertrain module on a lowboy trailer", ("ptmod", ML, MW * 0.9, MH * 0.9))
truck(t, -48.0, -18.5, 12.0, "Delivery: CDU skid on a flatbed", ("cdu", 3.0, 1.6, 2.2))
crane(t, -28.0, -20.0, 34.0, "Mobile crane for setting modules")
if P["future_du"]:
    for i in range(6):
        ghost(t, MX0, 44.0 + i * 5.6, ML, MW, MH, "Future DU 2: powertrain module %d" % (i + 1))
    ghost(t, 0.0, 44.0, BX1, BZ1, BH, "Future DU 2: hall (same as DU 1)")
    for i in range(P["cdus"]):
        ghost(t, 46.0 + (i % 3) * 13.5, 44.0 + (i // 3) * 6.0, 12.0, 2.4, 2.8, "Future DU 2: fluid cooler %d" % (i + 1))

# ---------------------------------------------------------------- cameras
t.camera("site", (150, 90, -90), (25, 0, 30), "Whole site, with the next deployment unit")
t.camera("modules", (-2, 22, -22), (-14, 1.5, 14), "RapidScale powertrain modules")
t.camera("building", (20, 60, -30), (20, 0, 18), "Hall cutaway")
t.camera("hall", (36, 11, HZ0 + 1), (20, 1.0, 16), "Data hall")
t.camera("aisle", (HX0 + P["cold_aisle"] + RD + P["hot_aisle"] / 2, 1.9, HZ0 + 1.2), (HX0 + P["cold_aisle"] + RD + P["hot_aisle"] / 2, 1.5, ROW_Z1), "Inside a RapidScale IT pod")
t.camera("rack", (HX0 + 0.4, 1.8, Z_AI0 - 1.5), (HX0 + P["cold_aisle"] + 0.6, 1.2, Z_AI0 + 2.0), "Vera Rubin NVL72 racks")
t.camera("cdu", (20, 4.8, 9.5), (14, 1.4, 3.0), "CDU skid gallery")
t.camera("delivery", (-10, 14, -36), (-36, 2, -18), "Module delivery and crane")
t.camera("yard", (100, 30, -30), (72, 2, 14), "Fluid coolers and chillers")
t.camera("plan", (25, 190, 30), (25, 0, 31), "Plan view")

stats = finish(t, ROOT, HERE)
c = t.counts()
print("wrote twin:", stats, "| VR NVL72 racks:", c["compute"] // 18, "| network racks:", c["netrack"], "| CDUs:", c["cdu"],
      "| fan walls:", c["fanwall"], "| powertrain modules:", c["ptmod"] + c["mptmod"], "| IT kW (Max-Q): %d" % IT_KW_MAXQ)
