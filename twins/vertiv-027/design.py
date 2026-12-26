#!/usr/bin/env python3
"""Twin #2: Vertiv 360AI reference design #027, NVIDIA GB300 NVL72, 2,512 kW IT in two pods.

Basis: Vertiv datasheet SL-80148 (04/25), read in full (research/raw/13b-vertiv-027-pdf-text.txt), thermal option 1
(chilled water, liquid-to-liquid CDUs).

Confirmed by the datasheet: IT load, rack counts and power, 4-to-make-3 power with four 1,800 A switchboards and
four 1,000 kVA UPS, two 240 kVA facility UPS, eight 500 kVA PDUs, eight 400 A busbars per pod, tap-off and power
shelf counts, two XDU1350 CDUs per pod, three CW205 air units per pod, three free-cooling chillers, 77/23 liquid/air.
Reported (Vertiv product pages, search-snippet level): CDU and chiller dimensions and ratings.
Estimated here, because the datasheet has no floor plan, areas or room sizes: every position and room, the
building, CW205 dimensions, pipe and busbar routing, pumps, batteries, and the transformers and generators
(the datasheet shows neither).

Run:  python3 twins/vertiv-027/design.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from twinlib import Twin  # noqa: E402
from blocks import define_rack_types, nvl72_rack  # noqa: E402

P = dict(
    pods=2, it_racks_per_row=4, support_racks_per_row=6,      # per row: 3 support, 4 compute, 3 support (schematic)
    rack_w=0.600, rack_d=1.200, rack_h=2.294, rack_kw=142.0, support_rack_kw=10.0,
    cdus_per_pod=2, cdu_kw=1368, crahs_per_pod=3, crah_kw=205, chillers=3, chiller_kw=1319,
    msbs=4, msb_a=1800, ups=4, ups_kva=1000, facility_ups=2, facility_ups_kva=240, pdus=8, pdu_kva=500,
    busbars_per_row=4, busbar_a=400, hot_aisle=1.8,
)
OVERRIDE = os.path.join(HERE, "params.json")
if os.path.exists(OVERRIDE):
    P.update(json.load(open(OVERRIDE)))

ROWS = P["pods"] * 2
N_IT, N_SUP = ROWS * P["it_racks_per_row"], ROWS * P["support_racks_per_row"]
IT_KW = N_IT * P["rack_kw"] + N_SUP * P["support_rack_kw"]

t = Twin("vertiv-027", "Vertiv reference design #027, GB300 NVL72, %s kW IT" % format(int(IT_KW), ","), meta=dict(
    subtitle="%d NVL72 racks (%s GPUs) and %d support racks in %d pods. Basis: Vertiv 360AI reference design #027, thermal option 1. "
             "The datasheet has no floor plan, so the arrangement is an estimate." % (N_IT, format(N_IT * 72, ","), N_SUP, P["pods"]),
    params=P,
    flythrough=["site", "building", "hall", "aisle", "rack", "cdu", "electrical", "yard", "site"],
    layer_shots=[dict(name="layer-power", cam="building", layers=["site", "power"]),
                 dict(name="layer-cooling", cam="building", layers=["site", "liquid", "air"])],
))

C, R, E = "confirmed", "reported", "estimate"
d = t.deftype
d("ground", "Site ground", "site", (0.60, 0.64, 0.56), nopick=1)
d("fence", "Perimeter security fence", "site", (0.25, 0.27, 0.30), bom="security-access", alpha=0.35, spec="no site is described in the datasheet; the boundary is an estimate", confidence="estimate")
d("paving", "Paved yard", "site", (0.46, 0.47, 0.48), nopick=1)
d("pad", "Equipment pad (concrete)", "site", (0.72, 0.72, 0.70), nopick=1)
d("slab", "Floor slab", "structure", (0.78, 0.78, 0.76), nopick=1)
d("wall", "Building shell", "structure", (0.72, 0.75, 0.79), alpha=0.14, spec="no building is described in the datasheet; 36 x 30 m is an estimate", confidence=E)
d("partition", "Interior partition", "structure", (0.75, 0.78, 0.82), alpha=0.12, nopick=1)
d("zone_hall", "Data hall floor", "structure", (0.84, 0.85, 0.86), nopick=1)
d("zone_elec", "Electrical room floor", "structure", (0.86, 0.80, 0.66), nopick=1)
d("zone_mech", "Pump room floor", "structure", (0.70, 0.80, 0.86), nopick=1)
define_rack_types(t, "Compute rack frame (datasheet lists OCP ORV3)", "8 per pod (confirmed); drawn at the NVL72 size of 600 x 1068 x 2294 mm")
d("suprack", "Support rack, 10 kW, 48U 600 x 1200 mm", "network", (0.33, 0.22, 0.50), spec="12 per pod; two 33 kVA power shelves each, 2N", unit_kw=10, confidence=C)
d("busway", "Busbar, 400 A, 240/415 V", "power", (0.82, 0.40, 0.10), bom="busway-tapoff", spec="8 per pod: 4 over each row, one per power source", confidence=C)
d("tapoff", "Tap-off box, 60 A", "power", (0.58, 0.26, 0.06), spec="2 per compute rack on each busbar; 2 per support rack", confidence=C)
d("feeder", "Busbar feeder from PDU", "power", (0.70, 0.34, 0.10), spec="routing is an estimate", confidence=E)
d("pdu", "PDU, 500 kVA", "power", (0.74, 0.62, 0.42), bom="pdu-rpp-500kva", spec="8 for the two pods (confirmed); position is an estimate", confidence=C)
d("ups", "IT UPS, 1,000 kVA", "power", (0.86, 0.62, 0.22), bom="ups-1000kva", spec="4 for the two pods, 4 to make 3", unit_kw=1000, confidence=C)
d("battery", "UPS battery cabinet", "power", (0.55, 0.60, 0.25), bom="ups-battery-strings", spec="type, runtime and count are not in the datasheet", confidence=E)
d("msb", "Main switchboard, 1,800 A", "power", (0.62, 0.52, 0.36), bom="lv-switchgear", spec="4, for IT and facility loads", confidence=C)
d("fups", "Facility UPS, 240 kVA", "power", (0.70, 0.58, 0.30), bom="facility-ups-240kva", spec="2N; supplies both cooling loops", confidence=C)
d("xfmr", "Transformer, about 1,500 kVA", "power", (0.42, 0.52, 0.44), bom="padmount-transformers", spec="not in the datasheet; one per switchboard, sized from 1,800 A", confidence=E)
d("gen", "Standby generator", "power", (0.88, 0.74, 0.16), bom="diesel-gensets-2p5mw", spec="not in the datasheet; one per switchboard assumed", confidence=E)
d("cdu", "Vertiv XDU1350 liquid-to-liquid CDU", "liquid", (0.62, 0.72, 0.82),
  bom="cdu-inrow-1350kw", spec="2 per pod, N+1 (confirmed); 900 x 1243 x 2069 mm and 1,368 kW at 4 C approach (reported)", confidence=C)
d("tcs_s", "Rack coolant loop, supply", "liquid", (0.20, 0.52, 0.90), shape="cyl", role="supply", spec="temperature not given for this option", confidence=E)
d("tcs_r", "Rack coolant loop, return", "liquid", (0.92, 0.40, 0.20), shape="cyl", role="return", confidence=E)
d("chw_s", "Chilled water with 30% propylene glycol, supply", "liquid", (0.10, 0.33, 0.70), shape="cyl", spec="glycol share confirmed; temperature and routing not given", confidence=E)
d("chw_r", "Chilled water with 30% propylene glycol, return", "liquid", (0.80, 0.28, 0.15), shape="cyl", confidence=E)
d("pump", "Chilled water pump", "liquid", (0.25, 0.50, 0.55), bom="primary-chw-pumps", spec="not in the datasheet", confidence=E)
d("chiller", "Vertiv FF3135 free-cooling chiller", "liquid", (0.80, 0.85, 0.90),
  bom="chiller-air-cooled-3mw", spec="3, N+1 (confirmed); 1,319 kW, 10.8 x 2.4 x 2.9 m (reported)", confidence=C)
d("fan", "Chiller fan", "liquid", (0.25, 0.27, 0.30), shape="cyl", nopick=1)
d("crah", "Vertiv CW205 perimeter air unit", "air", (0.42, 0.72, 0.70), bom="crah-fan-wall", spec="3 per pod, N+2 across the two pods (confirmed); about 205 kW; size is an estimate", confidence=C)

# ---------------------------------------------------------------- envelope
BX1, BZ1, BH = 36.0, 30.0, 7.0
HX0, HX1, HZ0, HZ1 = 8.0, 28.0, 8.0, 24.0
RD, RW, RH = P["rack_d"], P["rack_w"], P["rack_h"]
t.box0("ground", -64, -0.30, -14, 134, 0.28, 58)
FX0, FZ0, FX1, FZ1 = -58.0, -11.0, 67.0, 41.0                 # fence line, an estimate
for x, z, sx, sz in ((FX0, FZ0, FX1 - FX0, 0.06), (FX0, FZ1, FX1 - FX0, 0.06), (FX0, FZ0, 0.06, FZ1 - FZ0), (FX1, FZ0, 0.06, FZ1 - FZ0)):
    t.box0("fence", x, 0, z, sx, 2.6, sz)
t.box0("paving", -22, -0.02, -2, 20, 0.03, 34)
t.box0("paving", 37, -0.02, -2, 18, 0.03, 34)
t.box0("slab", 0, 0.0, 0, BX1, 0.06, BZ1)
t.box0("zone_hall", HX0, 0.06, HZ0, HX1 - HX0, 0.01, HZ1 - HZ0)
t.box0("zone_elec", 2.0, 0.06, 1.0, 32.0, 0.01, 6.0)
t.box0("zone_mech", 29.0, 0.06, 8.0, 5.5, 0.01, 16.0)
for (x, z, sx, sz) in [(0, 0, BX1, 0.25), (0, BZ1 - 0.25, BX1, 0.25), (0, 0, 0.25, BZ1), (BX1 - 0.25, 0, 0.25, BZ1)]:
    t.box0("wall", x, 0, z, sx, BH, sz)
for (x, z, sx, sz) in [(HX0 - 0.12, HZ0, 0.12, HZ1 - HZ0), (HX1, HZ0, 0.12, HZ1 - HZ0), (HX0, HZ0 - 0.12, HX1 - HX0, 0.12), (HX0, HZ1, HX1 - HX0, 0.12)]:
    t.box0("partition", x, 0, z, sx, 4.6, sz)

# ---------------------------------------------------------------- pods
ROW_LEN = (P["it_racks_per_row"] + P["support_racks_per_row"]) * RW      # 10 positions = 6 m
ROW_X0 = 14.0
ROW_X1 = ROW_X0 + ROW_LEN
POD_PITCH = 7.2
BUS_DZ = (-0.15, 0.05, 0.25, 0.45)
half_sup = P["support_racks_per_row"] // 2
bus_z = {}                                                               # (pod, row, source) -> z of that busbar
for k in range(P["pods"]):
    z0 = HZ0 + 1.9 + k * POD_PITCH
    hz0, hz1 = z0 + RD, z0 + RD + P["hot_aisle"]
    for r_i, (rn, zc, f) in enumerate((("A", z0 + RD / 2, -1), ("B", hz1 + RD / 2, +1))):
        tag = "Pod %d, row %s" % (k + 1, rn)
        rear = zc - f * RD / 2
        hdr_s, hdr_r = rear - f * 0.25, rear - f * 0.50                  # coolant headers just inside the hot aisle
        x, n_it, n_sup = ROW_X0, 0, 0
        for kind in ["sup"] * half_sup + ["it"] * P["it_racks_per_row"] + ["sup"] * half_sup:
            xc = x + RW / 2
            if kind == "it":
                n_it += 1
                nvl72_rack(t, xc, zc, f, "%s, NVL72 rack %d" % (tag, n_it), RW, RD, RH)
                for dz in BUS_DZ:
                    for dx in (-0.14, 0.14):
                        t.box("tapoff", xc + dx, 2.62, zc + f * dz, 0.20, 0.13, 0.13, group=tag)
                t.pipe("tcs_s", (xc - RW / 2 + 0.09, 2.42, rear + f * 0.08), (xc - RW / 2 + 0.09, 2.42, hdr_s), 0.05, group=tag)
                t.pipe("tcs_r", (xc + RW / 2 - 0.09, 2.52, rear + f * 0.22), (xc + RW / 2 - 0.09, 2.52, hdr_r), 0.05, group=tag)
            else:
                n_sup += 1
                t.box0("suprack", x + 0.02, 0.07, zc - RD / 2 + 0.03, RW - 0.04, 2.19, RD - 0.06, group="%s, support rack %d" % (tag, n_sup))
                for dz in (BUS_DZ[0], BUS_DZ[2]) if n_sup % 2 else (BUS_DZ[1], BUS_DZ[3]):
                    t.box("tapoff", xc, 2.62, zc + f * dz, 0.20, 0.13, 0.13, group=tag)
            x += RW
        for j, dz in enumerate(BUS_DZ):
            bus_z[(k, r_i, j)] = zc + f * dz
            t.box("busway", (ROW_X0 + ROW_X1) / 2, 2.78, zc + f * dz, ROW_LEN, 0.14, 0.11, group=tag + ", busbar %s" % "ABCD"[j])
        t.pipe("tcs_s", (ROW_X0 + 1.8, 2.42, hdr_s), (ROW_X1 + 1.3, 2.42, hdr_s), 0.15, group=tag)
        t.pipe("tcs_r", (ROW_X0 + 1.8, 2.52, hdr_r), (ROW_X1 + 1.3, 2.52, hdr_r), 0.15, group=tag)
    # CDU pair at the east end of the hot aisle, joined to both rows' headers
    hzc = (hz0 + hz1) / 2
    gm = "Pod %d coolant mains" % (k + 1)
    t.pipe("tcs_s", (ROW_X1 + 1.3, 2.42, hz0 + 0.25), (ROW_X1 + 1.3, 2.42, hz1 - 0.25), 0.18, group=gm)
    t.pipe("tcs_r", (ROW_X1 + 1.3, 2.52, hz0 + 0.50), (ROW_X1 + 1.3, 2.52, hz1 - 0.50), 0.18, group=gm)
    for i in range(P["cdus_per_pod"]):
        cz = hzc - 1.0 + i * 1.1
        g = "Pod %d, CDU %d" % (k + 1, i + 1)
        t.box0("cdu", ROW_X1 + 1.6, 0.07, cz, 1.243, 2.069, 0.9, group=g)
        t.pipe("tcs_s", (ROW_X1 + 1.3, 2.42, cz + 0.3), (ROW_X1 + 1.9, 2.42, cz + 0.3), 0.14, group=g)
        t.pipe("tcs_r", (ROW_X1 + 1.3, 2.52, cz + 0.6), (ROW_X1 + 1.9, 2.52, cz + 0.6), 0.14, group=g)
        t.pipe("chw_s", (ROW_X1 + 2.5, 2.14, cz + 0.3), (ROW_X1 + 2.5, 3.40, cz + 0.3), 0.14, group=g)
        t.pipe("chw_r", (ROW_X1 + 2.5, 2.14, cz + 0.6), (ROW_X1 + 2.5, 3.70, cz + 0.6), 0.14, group=g)
    # perimeter air units at the west end of the pod
    for i in range(P["crahs_per_pod"]):
        cz = z0 - 1.25 + i * 2.35
        g = "Pod %d, air unit %d" % (k + 1, i + 1)
        t.box0("crah", HX0 + 0.3, 0.07, cz, 0.9, 2.0, 2.2, group=g)
        t.pipe("chw_s", (HX0 + 0.6, 2.07, cz + 0.8), (HX0 + 0.6, 3.40, cz + 0.8), 0.10, group=g)
        t.pipe("chw_r", (HX0 + 0.9, 2.07, cz + 1.4), (HX0 + 0.9, 3.70, cz + 1.4), 0.10, group=g)

# ---------------------------------------------------------------- PDUs along the north wall, one feeder per busbar pair
for j in range(P["pdus"]):
    k, src = divmod(j, 4)
    px = ROW_X0 + 0.05 + j * 0.75
    g = "PDU %d (pod %d, source %s)" % (j + 1, k + 1, "ABCD"[src])
    t.box0("pdu", px, 0.07, HZ1 - 1.0, 0.65, 2.0, 0.85, group=g)
    zs = [bus_z[(k, r_i, src)] for r_i in (0, 1)]
    t.box0("feeder", px + 0.27, 2.07, HZ1 - 0.63, 0.11, 1.10 + src * 0.06, 0.11, group=g)
    t.box0("feeder", px + 0.27, 3.10 + src * 0.06, min(zs), 0.11, 0.11, HZ1 - 0.52 - min(zs), group=g)
    for zb in zs:
        t.box0("feeder", px + 0.27, 2.85, zb - 0.055, 0.11, 0.25 + src * 0.06, 0.11, group=g)

# ---------------------------------------------------------------- chilled water: yard main, north run, hall headers
CX = ROW_X1 + 2.5                                                         # header above the CDUs
t.pipe("chw_s", (CX, 3.40, HZ0 + 1.0), (CX, 3.40, HZ1 + 0.7), 0.28)
t.pipe("chw_r", (CX, 3.70, HZ0 + 1.0), (CX, 3.70, HZ1 + 1.1), 0.28)
t.pipe("chw_s", (HX0 + 0.6, 3.40, HZ0 + 0.6), (HX0 + 0.6, 3.40, HZ1 + 0.7), 0.20)
t.pipe("chw_r", (HX0 + 0.9, 3.70, HZ0 + 0.6), (HX0 + 0.9, 3.70, HZ1 + 1.1), 0.20)
t.pipe("chw_s", (HX0 + 0.6, 3.40, HZ1 + 0.7), (38.0, 3.40, HZ1 + 0.7), 0.30)
t.pipe("chw_r", (HX0 + 0.9, 3.70, HZ1 + 1.1), (38.6, 3.70, HZ1 + 1.1), 0.30)
t.pipe("chw_s", (38.0, 3.40, 3.0), (38.0, 3.40, HZ1 + 0.7), 0.30)
t.pipe("chw_r", (38.6, 3.70, 3.0), (38.6, 3.70, HZ1 + 1.1), 0.30)
for i in range(P["chillers"]):
    z = 2.0 + i * 6.0
    name = "Chiller %d" % (i + 1)
    t.box0("pad", 40.5, 0.0, z - 0.3, 11.8, 0.15, 3.0)
    t.box0("chiller", 41.0, 0.15, z, 10.846, 2.6, 2.362, group=name)
    for a in range(8):
        for b in range(2):
            t.cyl("fan", 41.9 + a * 1.3, 2.85, z + 0.6 + b * 1.15, 1.0, 0.2, group=name)
    t.pipe("chw_s", (38.0, 3.40, z + 0.8), (41.0, 3.40, z + 0.8), 0.20, group=name)
    t.pipe("chw_r", (38.6, 3.70, z + 1.6), (41.0, 3.70, z + 1.6), 0.20, group=name)
for i in range(3):
    t.box0("pump", 30.0, 0.07, 16.5 + i * 2.4, 1.8, 1.0, 0.9, group="Pump room, pump %d" % (i + 1))
    t.cyl("pump", 32.3, 0.60, 16.95 + i * 2.4, 0.7, 0.8, "x", group="Pump room, pump %d" % (i + 1))
for i in range(P["facility_ups"]):
    g = "Facility UPS %s" % "AB"[i]
    t.box0("fups", 30.0, 0.07, 9.0 + i * 3.4, 1.4, 2.0, 0.9, group=g)
    for b in range(2):
        t.box0("battery", 31.8 + b * 0.65, 0.07, 9.0 + i * 3.4, 0.6, 2.0, 0.9, group=g)

# ---------------------------------------------------------------- four power sources: room line-ups and yard
for i in range(P["msbs"]):
    x0 = 3.0 + i * 7.8
    name = "Power source %s" % "ABCD"[i]
    t.box0("msb", x0, 0.07, 1.6, 3.75, 2.3, 1.2, group=name)        # one line-up per switchboard, so parts.csv counts 4
    t.box0("ups", x0, 0.07, 4.4, 2.4, 2.0, 1.0, group=name)
    for b in range(4):
        t.box0("battery", x0 + 2.8 + b * 0.65, 0.07, 4.4, 0.6, 2.0, 0.9, group=name)
    zy = 2.0 + i * 7.2
    t.box0("pad", -5.0, 0.0, zy - 0.3, 3.6, 0.15, 3.2)
    t.box0("xfmr", -4.5, 0.15, zy, 2.4, 2.3, 2.3, group=name)
    t.box0("pad", -19.0, 0.0, zy - 0.4, 11.6, 0.15, 3.6)
    t.box0("gen", -18.5, 0.15, zy, 10.6, 3.2, 2.8, group=name)

# ---------------------------------------------------------------- cameras
p1 = HZ0 + 1.9
t.camera("site", (70, 48, -34), (16, 0, 15), "Whole site")
t.camera("building", (18, 46, -20), (18, 0, 15), "Building cutaway")
t.camera("hall", (31, 10, 5), (18, 1.0, 16), "Data hall")
t.camera("aisle", (ROW_X0 - 3.0, 2.0, p1 + RD + 0.9), (ROW_X0 + 4, 1.4, p1 + RD + 0.9), "Hot aisle and coolant headers")
t.camera("rack", (ROW_X0 + 0.4, 1.9, p1 - 2.6), (ROW_X0 + 2.4, 1.2, p1 + 0.3), "NVL72 racks")
t.camera("cdu", (ROW_X1 + 5.5, 4.2, p1 - 2.5), (ROW_X1 + 1.6, 1.4, p1 + 2.2), "CDU pair")
t.camera("electrical", (-2, 12, -6), (14, 1, 4), "Electrical room")
t.camera("yard", (62, 20, -10), (44, 2, 9), "Chiller yard")
t.camera("plan", (18, 90, 14.5), (18, 0, 15), "Plan view")

# ---------------------------------------------------------------- attach BOM names and prices for parts shared with twin #1
bom_path = os.path.join(ROOT, "data", "bom-vertiv-027.json")
items = {i["id"]: i for i in json.load(open(bom_path))["items"]} if os.path.exists(bom_path) else {}
for ty in t.types.values():
    it = items.get(ty["info"].get("bom"))
    if not it:
        ty["info"].pop("bom", None)
        continue
    names = [s["name"] for s in it.get("suppliers", [])[:6]]
    if names:
        ty["info"]["vendors"] = ", ".join(names)
    lo, hi = it.get("unit_cost_usd_low"), it.get("unit_cost_usd_high")
    if lo is not None:
        fmt = lambda v: "$" + format(int(round(v)), ",")
        ty["info"]["unit_cost_usd"] = (fmt(lo) if (hi is None or hi == lo) else fmt(lo) + " to " + fmt(hi)) + (
            "" if it.get("price_unit", "each") == "each" else " " + it["price_unit"])
    ty["info"]["bom_id"] = it["id"]
    ty["info"]["bom"] = it["name"]

power_path = os.path.join(ROOT, "data", "loadflow-vertiv-027.json")          # results of tools/loadflow.py, shown in the viewer
if os.path.exists(power_path):
    t.meta["power"] = json.load(open(power_path))

stats = t.write_all(os.path.join(HERE, "out"))
c = t.counts()
print("wrote twin:", stats, "| NVL72 racks:", c["frame"] // 6, "| support racks:", c["suprack"], "| CDUs:", c["cdu"], "| air units:", c["crah"],
      "| busbars:", c["busway"], "| PDUs:", c["pdu"], "| UPS:", c["ups"], "| IT kW: %d" % IT_KW)
