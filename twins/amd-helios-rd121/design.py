#!/usr/bin/env python3
"""Twin #3: Schneider Electric Reference Design 121, AMD Helios (MI455X) greenfield hall, 10,440 kW IT.

Basis: RD121DS Rev 0 (ANSI, 480 V, 60 Hz), read in full (research/raw/21-rd121-datasheet-text.txt, layout on page 9).

Confirmed by the datasheet: IT load, 40 AI racks at 246 kW and 22 support racks (up to 45 kW), two AI pods of two rows
(10 AI racks per row, support racks at one end) and one support pod, ducted 6 ft hot aisles, four 3.75 MW powertrains
(4 makes 3) each with a 5,000 A / 65 kA switchboard and three 1,250 kW UPS (5 min), four 1,600 A RPPs per AI row,
16 x 60 A feeds per AI rack, 6+2 72 kW power shelves, two 2 MW mechanical powertrains with 2 x 500 kW UPS (2N),
seven fan walls (N+1, hot aisle option), three MCDU-70 CDUs per AI pod (N+1) in a gallery on the west wall,
loop temperatures, chillers (XCAF, N+1) and adiabatic dry coolers (N+1), 20,000 + 5,000 gal storage,
IT floor 6,516 ft2 and overall 43,251 ft2.
Reported (press): Helios rack frame size (Open Rack Wide, about 1.2 x 1.3 m), 72 GPUs and 18 compute trays per rack.
Estimated: building proportions and every room outside the hall, positions inside the hall beyond the published layout,
chiller and dry-cooler counts and sizes (the datasheet gives only redundancy), cable and pipe routing, yard layout.

Run:  python3 twins/amd-helios-rd121/design.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from twinlib import Twin  # noqa: E402
from blocks import HELIOS_D, HELIOS_W, define_helios_types, helios_rack  # noqa: E402

P = dict(
    ai_pods=2, ai_racks_per_row=10, ai_kw=246.0, support_racks=22, support_kw_avg=600 / 22, sup_w=0.6, sup_d=1.2,
    hot_aisle=1.83, it_trains=4, train_mw=3.75, ups_per_train=3, ups_kw=1250, mech_trains=2, mech_mw=2.0,
    mech_ups=2, mech_ups_kw=500, rpps_per_row=4, fan_walls=7, cdus_per_pod=3, cdu_kw=2500,
    chillers=3, chiller_kw=1300, dry_coolers=10, dry_cooler_kw=1100,
)
OVERRIDE = os.path.join(HERE, "params.json")
if os.path.exists(OVERRIDE):
    P.update(json.load(open(OVERRIDE)))
N_AI = P["ai_pods"] * 2 * P["ai_racks_per_row"]
IT_KW = round(N_AI * P["ai_kw"] + P["support_racks"] * P["support_kw_avg"])

t = Twin("amd-helios-rd121", "Schneider RD121: AMD Helios MI455X hall, %s kW IT" % format(IT_KW, ","), meta=dict(
    subtitle="%d AMD Helios racks (%s GPUs) at 246 kW and %d support racks in two AI pods and a support pod. Basis: Schneider "
             "Electric Reference Design 121 (greenfield, ANSI). Building proportions, rooms outside the hall and the yard are estimates."
             % (N_AI, format(N_AI * 72, ","), P["support_racks"]),
    params=P,
    flythrough=["site", "building", "hall", "aisle", "rack", "cdu", "electrical", "yard", "site"],
    layer_shots=[dict(name="layer-power", cam="building", layers=["site", "power"]),
                 dict(name="layer-cooling", cam="building", layers=["site", "liquid", "air"])],
))

C, R, E = "confirmed", "reported", "estimate"
d = t.deftype
d("ground", "Site ground", "site", (0.60, 0.64, 0.56), nopick=1)
d("paving", "Paved yard", "site", (0.46, 0.47, 0.48), nopick=1)
d("pad", "Equipment pad (concrete)", "site", (0.72, 0.72, 0.70), nopick=1)
d("fence", "Perimeter security fence", "site", (0.25, 0.27, 0.30), alpha=0.35, bom="security-access", spec="site boundary is an estimate", confidence=E)
d("slab", "Floor slab", "structure", (0.78, 0.78, 0.76), nopick=1)
d("wall", "Building shell", "structure", (0.72, 0.75, 0.79), alpha=0.14, spec="43,251 ft2 overall (confirmed); 64 x 63 m proportions are an estimate", confidence=C)
d("partition", "Interior partition", "structure", (0.75, 0.78, 0.82), alpha=0.12, nopick=1)
d("zone_hall", "Data hall floor, 6,516 ft2", "structure", (0.84, 0.85, 0.86), spec="IT floor area confirmed", confidence=C)
d("zone_elec", "Electrical room floor", "structure", (0.86, 0.80, 0.66), nopick=1)
d("zone_mech", "Mechanical room floor", "structure", (0.70, 0.80, 0.86), nopick=1)
d("zone_supp", "Support space (offices, loading, storage)", "structure", (0.88, 0.87, 0.84), spec="use and layout are estimates", confidence=E)
d("containment", "Ducted hot aisle containment, 6 ft", "air", (0.95, 0.75, 0.72), alpha=0.25, spec="confirmed option (the other is rear-door heat exchangers)", confidence=C)
define_helios_types(t)
d("suprack", "Support rack, NetShelter SX, up to 45 kW", "network", (0.33, 0.22, 0.50),
  spec="22 racks (confirmed); 2N 33 kW power shelves; 27.3 kW average so the hall totals 10,440 kW (derived)", unit_kw=27.3, confidence=C)
d("rpp", "Remote power panel, 1,600 A", "power", (0.74, 0.62, 0.42), bom="lv-switchgear", spec="four per AI row, A/B/C/D, which also feed the support pod (confirmed)", confidence=C)
d("feed", "Rack feed cables (16 x 60 A per AI rack)", "power", (0.82, 0.40, 0.10), spec="count confirmed; routing on overhead tray is an estimate", confidence=C)
d("tray", "Overhead cable tray", "power", (0.55, 0.55, 0.55), nopick=1)
d("swbd", "Main switchboard, 5,000 A, 65 kA (QED-2)", "power", (0.62, 0.52, 0.36), bom="lv-switchgear", spec="one per IT powertrain", confidence=C)
d("ups", "UPS, 1,250 kW (Galaxy VXL)", "power", (0.86, 0.62, 0.22), bom="ups-1000kva", spec="three per IT powertrain, 5 minutes", unit_kw=1250, confidence=C)
d("battery", "UPS battery cabinet", "power", (0.55, 0.60, 0.25), bom="ups-battery-strings", spec="count and chemistry are estimates", confidence=E)
d("mswbd", "Mechanical switchboard, 2,500 A, 42 kA", "power", (0.58, 0.50, 0.40), bom="lv-switchgear", spec="one per mechanical powertrain, 2N", confidence=C)
d("mups", "Facility cooling UPS, 500 kW (Galaxy VL)", "power", (0.70, 0.58, 0.30), bom="facility-ups-240kva", spec="2N; carries CDUs and pumps", confidence=C)
d("xfmr", "MV/LV transformer, 3.75 MVA (IT)", "power", (0.42, 0.52, 0.44), bom="padmount-transformers", spec="one per IT powertrain; rating from the 3.75 MW powertrain", confidence=C)
d("mxfmr", "MV/LV transformer, 2 MVA (mechanical)", "power", (0.42, 0.52, 0.44), bom="padmount-transformers", confidence=C)
d("gen", "Diesel generator, 3.75 MW (IT)", "power", (0.88, 0.74, 0.16), bom="diesel-gensets-2p5mw", spec="one per IT powertrain, distributed redundant", unit_kw=3750, confidence=C)
d("mgen", "Diesel generator, 2 MW (mechanical)", "power", (0.88, 0.74, 0.16), bom="diesel-gensets-2p5mw", spec="2N", unit_kw=2000, confidence=C)
d("cdu", "Motivair MCDU-70 liquid-to-liquid CDU", "liquid", (0.62, 0.72, 0.82), bom="cdu-inrow-1350kw",
  spec="three per AI pod, N+1 (confirmed); up to 2.5 MW each (reported); size an estimate", confidence=C)
d("tcs_s", "TCS supply, 40 C", "liquid", (0.20, 0.52, 0.90), shape="cyl", role="supply", spec="temperature confirmed; routing an estimate", confidence=C)
d("tcs_r", "TCS return, 49.3 C", "liquid", (0.92, 0.40, 0.20), shape="cyl", role="return", confidence=C)
d("ht_s", "High-temperature water supply, 36 C", "liquid", (0.10, 0.45, 0.62), shape="cyl", spec="CDU primary loop to dry coolers", confidence=C)
d("ht_r", "High-temperature water return, 48 C", "liquid", (0.78, 0.36, 0.18), shape="cyl", confidence=C)
d("chw_s", "Chilled water supply, 20 C", "liquid", (0.10, 0.33, 0.70), shape="cyl", spec="to fan walls", confidence=C)
d("chw_r", "Chilled water return, 30 C", "liquid", (0.80, 0.28, 0.15), shape="cyl", confidence=C)
d("fanwall", "Uniflair FWCV chilled-water fan wall", "air", (0.42, 0.72, 0.70), bom="crah-fan-wall", spec="seven, N+1 (confirmed); size an estimate", confidence=C)
d("chiller", "Uniflair XCAF free-cooling chiller", "liquid", (0.80, 0.85, 0.90), bom="chiller-air-cooled-3mw",
  spec="N+1 (confirmed); three of about 1.3 MW is an estimate", confidence=E)
d("drycooler", "Guntner GFD V-shape adiabatic dry cooler", "liquid", (0.74, 0.80, 0.78), bom="dry-adiabatic-coolers",
  spec="N+1 (confirmed); ten of about 1.1 MW is an estimate", confidence=E)
d("fan", "Fan", "liquid", (0.25, 0.27, 0.30), shape="cyl", nopick=1)
d("tank", "Thermal storage tank", "liquid", (0.70, 0.74, 0.78), shape="cyl", bom="thermal-storage-water-tank",
  spec="20,000 gal high-temperature loop and 5,000 gal low-temperature loop (confirmed); 5 minutes ride-through", confidence=C)
d("pump", "Facility pump", "liquid", (0.25, 0.50, 0.55), bom="primary-chw-pumps", spec="count is an estimate", confidence=E)

# ---------------------------------------------------------------- envelope (43,251 ft2 = 4,018 m2; 64 x 63 m)
BX1, BZ1, BH = 64.0, 63.0, 8.0
HX0, HX1, HZ0, HZ1 = 6.0, 30.0, 20.0, 45.2              # hall 24 x 25.2 m = 605 m2 (6,516 ft2)
t.box0("ground", -60, -0.30, -30, 200, 0.28, 125)
FX0, FZ0, FX1, FZ1 = -54.0, -24.0, 132.0, 90.0
for x, z, sx, sz in ((FX0, FZ0, FX1 - FX0, 0.06), (FX0, FZ1, FX1 - FX0, 0.06), (FX0, FZ0, 0.06, FZ1 - FZ0), (FX1, FZ0, 0.06, FZ1 - FZ0)):
    t.box0("fence", x, 0, z, sx, 2.6, sz)
t.box0("paving", -36, -0.02, 0, 34, 0.03, 63)
t.box0("paving", 66, -0.02, 0, 60, 0.03, 63)
t.box0("slab", 0, 0.0, 0, BX1, 0.06, BZ1)
t.box0("zone_hall", HX0, 0.06, HZ0, HX1 - HX0, 0.01, HZ1 - HZ0)
t.box0("zone_elec", 1.0, 0.06, 1.0, 62.0, 0.01, 16.0)
t.box0("zone_mech", 1.0, 0.06, HZ0, 4.4, 0.01, HZ1 - HZ0)
t.box0("zone_mech", 32.0, 0.06, 20.0, 12.0, 0.01, 25.0)
t.box0("zone_supp", 46.0, 0.06, 20.0, 17.0, 0.01, 42.0)
t.box0("zone_supp", 1.0, 0.06, 47.0, 44.0, 0.01, 15.0)
for (x, z, sx, sz) in [(0, 0, BX1, 0.25), (0, BZ1 - 0.25, BX1, 0.25), (0, 0, 0.25, BZ1), (BX1 - 0.25, 0, 0.25, BZ1)]:
    t.box0("wall", x, 0, z, sx, BH, sz)
for (x, z, sx, sz) in [(HX0 - 0.12, HZ0, 0.12, HZ1 - HZ0), (HX1, HZ0, 0.12, HZ1 - HZ0), (HX0, HZ0 - 0.12, HX1 - HX0, 0.12),
                       (HX0, HZ1, HX1 - HX0, 0.12), (0.25, 18.0, BX1 - 0.5, 0.12)]:
    t.box0("partition", x, 0, z, sx, 5.0, sz)

# ---------------------------------------------------------------- pods: rows run east-west, support racks at the west end
ROW_X0 = HX0 + 3.4                                       # past the west fan walls and RPPs
RPP_W = 0.8
POD_Z = [HZ0 + 1.8, HZ0 + 9.6]                           # north edge of row A for each AI pod
SUP_PER_ROW = [[4, 3], [4, 3]]                           # 7 support racks per AI pod (layout page 9)
row_ends = []


def rpp_pair(x, zc, tag, side):
    for j in range(2):
        t.box0("rpp", x, 0.07, zc - 0.62 + j * 0.62, RPP_W, 2.1, 0.6, group="%s, RPP %s" % (tag, "AB" if side == "w" else "CD"))


for k, z0 in enumerate(POD_Z):
    hz0 = z0 + HELIOS_D
    hz1 = hz0 + P["hot_aisle"]
    for r_i, (rn, zc, f) in enumerate((("A", z0 + HELIOS_D / 2, -1), ("B", hz1 + HELIOS_D / 2, +1))):
        tag = "AI pod %d, row %s" % (k + 1, rn)
        rear = zc - f * HELIOS_D / 2
        x = ROW_X0 + RPP_W + 0.1
        rpp_pair(ROW_X0, zc, tag, "w")
        for s in range(SUP_PER_ROW[k][r_i]):
            t.box0("suprack", x + 0.02, 0.07, zc - P["sup_d"] / 2 + 0.03, P["sup_w"] - 0.04, 2.19, P["sup_d"] - 0.06, group="%s, support rack %d" % (tag, s + 1))
            x += P["sup_w"]
        x += (4 - SUP_PER_ROW[k][r_i]) * P["sup_w"]           # keep the AI racks aligned across the aisle
        hdr_s, hdr_r = rear - f * 0.25, rear - f * 0.55
        ai_x0 = x
        for n in range(P["ai_racks_per_row"]):
            xc = x + HELIOS_W / 2
            g = "%s, Helios rack %d" % (tag, n + 1)
            helios_rack(t, xc, zc, f, g)
            t.pipe("tcs_s", (xc - 0.48, 2.45, rear + f * 0.09), (xc - 0.48, 2.45, hdr_s), 0.06, group=g)
            t.pipe("tcs_r", (xc + 0.48, 2.55, rear + f * 0.09), (xc + 0.48, 2.55, hdr_r), 0.06, group=g)
            for j in range(4):                               # one bundle of four 60 A feeds from each RPP side
                t.box("feed", xc - 0.36 + j * 0.24, 2.62, zc + f * 0.2, 0.08, 0.06, 0.6, group=g)
            x += HELIOS_W
        rpp_pair(x + 0.1, zc, tag, "e")
        t.box("tray", (ROW_X0 + x + RPP_W) / 2, 2.72, zc + f * 0.2, x + RPP_W - ROW_X0, 0.08, 0.7, group=tag)
        t.pipe("tcs_s", (ai_x0, 2.45, hdr_s), (x, 2.45, hdr_s), 0.16, group=tag)
        t.pipe("tcs_r", (ai_x0, 2.55, hdr_r), (x, 2.55, hdr_r), 0.16, group=tag)
        row_ends.append((ai_x0, hdr_s, hdr_r))
    t.box0("containment", ROW_X0, 2.35, hz0, x + RPP_W + 0.1 - ROW_X0, 2.6, hz1 - hz0, group="AI pod %d, hot aisle" % (k + 1))
    # TCS mains west along the hot aisle to the CDU gallery
    gm = "AI pod %d, TCS mains" % (k + 1)
    a, b = row_ends[-2], row_ends[-1]
    t.pipe("tcs_s", (a[0], 2.45, a[1]), (a[0], 2.45, b[1]), 0.2, group=gm)
    t.pipe("tcs_r", (a[0], 2.55, a[2]), (a[0], 2.55, b[2]), 0.2, group=gm)
    mz = (hz0 + hz1) / 2
    t.pipe("tcs_s", (2.4, 3.1, mz - 0.25), (a[0], 3.1, mz - 0.25), 0.22, group=gm)
    t.pipe("tcs_r", (2.4, 3.3, mz + 0.25), (a[0], 3.3, mz + 0.25), 0.22, group=gm)
    t.pipe("tcs_s", (a[0], 2.45, mz - 0.25), (a[0], 3.1, mz - 0.25), 0.2, group=gm)
    t.pipe("tcs_r", (a[0], 2.55, mz + 0.25), (a[0], 3.3, mz + 0.25), 0.2, group=gm)
    # three CDUs per AI pod in the west gallery
    for i in range(P["cdus_per_pod"]):
        cz = z0 - 1.4 + i * 2.4
        g = "AI pod %d, CDU %d" % (k + 1, i + 1)
        t.box0("cdu", 1.3, 0.07, cz, 2.2, 2.2, 1.6, group=g)
        t.pipe("tcs_s", (2.4, 2.4, cz + 0.5), (2.4, 3.1, cz + 0.5), 0.14, group=g)
        t.pipe("tcs_r", (2.6, 2.4, cz + 1.1), (2.6, 3.3, cz + 1.1), 0.14, group=g)
        t.pipe("ht_s", (1.6, 2.27, cz + 0.5), (1.6, 3.8, cz + 0.5), 0.14, group=g)
        t.pipe("ht_r", (1.9, 2.27, cz + 1.1), (1.9, 4.1, cz + 1.1), 0.14, group=g)

# support pod: two rows of four racks facing a contained hot aisle
SZ0 = HZ0 + 17.6
for r_i, (rn, zc, f) in enumerate((("A", SZ0 + 0.6, -1), ("B", SZ0 + 1.2 + P["hot_aisle"] + 0.6, +1))):
    tag = "Support pod, row %s" % rn
    for s in range(4):
        x = ROW_X0 + 5.0 + s * P["sup_w"]
        t.box0("suprack", x + 0.02, 0.07, zc - 0.57, P["sup_w"] - 0.04, 2.19, 1.14, group="%s, support rack %d" % (tag, s + 1))
t.box0("containment", ROW_X0 + 4.0, 2.35, SZ0 + 1.2, 4.3, 2.6, P["hot_aisle"], group="Support pod, hot aisle")

# fan walls: three on the west wall, four on the east wall (layout page 9)
for i, (x, z) in enumerate([(HX0 + 0.3, HZ0 + 2.0), (HX0 + 0.3, HZ0 + 10.0), (HX0 + 0.3, HZ0 + 18.0),
                            (HX1 - 1.3, HZ0 + 1.0), (HX1 - 1.3, HZ0 + 7.2), (HX1 - 1.3, HZ0 + 13.4), (HX1 - 1.3, HZ0 + 19.6)]):
    g = "Fan wall %d" % (i + 1)
    t.box0("fanwall", x, 0.07, z, 1.0, 3.2, 4.6, group=g)
    t.pipe("chw_s", (x + 0.5, 3.27, z + 1.0), (x + 0.5, 4.4, z + 1.0), 0.12, group=g)
    t.pipe("chw_r", (x + 0.5, 3.27, z + 3.0), (x + 0.5, 4.7, z + 3.0), 0.12, group=g)

# ---------------------------------------------------------------- mechanical room, headers to the east yard
for z, key, ht in ((HZ1 + 0.6, "chw_s", 4.4), (HZ1 + 1.0, "chw_r", 4.7)):
    t.pipe(key, (HX0 + 0.8, ht, z), (66.0, ht, z), 0.3)
t.pipe("chw_s", (HX0 + 0.8, 4.4, HZ0 + 1.0), (HX0 + 0.8, 4.4, HZ1 + 0.6), 0.22)
t.pipe("chw_r", (HX0 + 0.8, 4.7, HZ0 + 1.0), (HX0 + 0.8, 4.7, HZ1 + 1.0), 0.22)
t.pipe("chw_s", (HX1 - 0.8, 4.4, HZ0 + 1.0), (HX1 - 0.8, 4.4, HZ1 + 0.6), 0.22)
t.pipe("chw_r", (HX1 - 0.8, 4.7, HZ0 + 1.0), (HX1 - 0.8, 4.7, HZ1 + 1.0), 0.22)
t.pipe("ht_s", (1.6, 3.8, HZ0 - 1.0), (1.6, 3.8, HZ0 + 16.0), 0.3)
t.pipe("ht_r", (1.9, 4.1, HZ0 - 1.5), (1.9, 4.1, HZ0 + 16.0), 0.3)
t.pipe("ht_s", (1.6, 3.8, HZ0 - 1.0), (66.0, 3.8, HZ0 - 1.0), 0.32)
t.pipe("ht_r", (1.9, 4.1, HZ0 - 1.5), (66.0, 4.1, HZ0 - 1.5), 0.32)
for i in range(6):
    g = "Mechanical room, pump %d" % (i + 1)
    t.box0("pump", 33.0 + (i % 3) * 3.6, 0.07, 22.0 + (i // 3) * 4.0, 2.0, 1.1, 1.0, group=g)
for i in range(P["mech_ups"]):
    g = "Facility cooling UPS %s" % "AB"[i]
    t.box0("mups", 33.0 + i * 5.0, 0.07, 34.0, 2.2, 2.0, 1.0, group=g)
    for b in range(3):
        t.box0("battery", 33.0 + i * 5.0 + b * 0.65, 0.07, 36.0, 0.6, 2.0, 0.9, group=g)
for i, (vol_gal, label) in enumerate(((20000, "high-temperature loop"), (5000, "low-temperature loop"))):
    dia = 4.2 if vol_gal > 10000 else 2.8
    h = vol_gal * 0.003785 / (3.1416 * dia * dia / 4)
    t.cyl("tank", 70.0 + i * 6.0, h / 2, 6.0, dia, h, group="Thermal storage, %s (%s gal)" % (label, format(vol_gal, ",")))

# ---------------------------------------------------------------- east yard: chillers and dry coolers
for i in range(P["chillers"]):
    z = 22.0 + i * 5.0
    g = "Chiller %d" % (i + 1)
    t.box0("pad", 69.5, 0.0, z - 0.3, 12.6, 0.15, 3.0)
    t.box0("chiller", 70.0, 0.15, z, 11.6, 2.6, 2.3, group=g)
    for a in range(8):
        for b in range(2):
            t.cyl("fan", 70.9 + a * 1.35, 2.85, z + 0.6 + b * 1.1, 1.0, 0.2, group=g)
    t.pipe("chw_s", (66.0, 4.4, z + 0.8), (70.0, 4.4, z + 0.8), 0.2, group=g)
    t.pipe("chw_r", (66.0, 4.7, z + 1.5), (70.0, 4.7, z + 1.5), 0.2, group=g)
t.pipe("chw_s", (66.0, 4.4, 22.8), (66.0, 4.4, HZ1 + 0.6), 0.3)
t.pipe("chw_r", (66.0, 4.7, 23.5), (66.0, 4.7, HZ1 + 1.0), 0.3)
for i in range(P["dry_coolers"]):
    col, row = divmod(i, 5)
    x, z = 88.0 + col * 15.0, 2.0 + row * 11.5
    g = "Dry cooler %d" % (i + 1)
    t.box0("pad", x - 0.5, 0.0, z - 0.5, 13.0, 0.15, 3.4)
    t.box0("drycooler", x, 0.15, z, 12.0, 2.8, 2.4, group=g)
    for a in range(6):
        t.cyl("fan", x + 1.0 + a * 2.0, 3.05, z + 1.2, 1.6, 0.2, group=g)
    t.pipe("ht_s", (86.0, 3.8, z + 0.6), (x, 3.8, z + 0.6), 0.18, group=g)
    t.pipe("ht_r", (86.5, 4.1, z + 1.8), (x, 4.1, z + 1.8), 0.18, group=g)
t.pipe("ht_s", (66.0, 3.8, HZ0 - 1.0), (86.0, 3.8, HZ0 - 1.0), 0.32)
t.pipe("ht_r", (66.0, 4.1, HZ0 - 1.5), (86.5, 4.1, HZ0 - 1.5), 0.32)
t.pipe("ht_s", (86.0, 3.8, 2.6), (86.0, 3.8, 48.6), 0.3)
t.pipe("ht_r", (86.5, 4.1, 3.8), (86.5, 4.1, 49.8), 0.3)

# ---------------------------------------------------------------- electrical rooms (south) and west power yard
for i in range(P["it_trains"]):
    x0 = 2.0 + i * 11.0
    name = "IT powertrain %s" % "ABCD"[i]
    t.box0("swbd", x0, 0.07, 2.0, 8.0, 2.3, 1.2, group=name)
    for u in range(P["ups_per_train"]):
        t.box0("ups", x0 + u * 2.7, 0.07, 6.0, 2.4, 2.0, 1.1, group=name)
    for b in range(6):
        t.box0("battery", x0 + b * 1.3, 0.07, 9.5, 1.2, 2.0, 0.9, group=name)
    t.box0("swbd", x0, 0.07, 13.0, 8.0, 2.3, 1.0, group=name + " distribution")
    zy = 1.0 + i * 12.0
    t.box0("pad", -9.5, 0.0, zy - 0.3, 4.2, 0.15, 3.6)
    t.box0("xfmr", -9.0, 0.15, zy, 3.2, 2.6, 3.0, group=name)
    t.box0("pad", -30.5, 0.0, zy - 0.4, 15.4, 0.15, 4.2)
    t.box0("gen", -30.0, 0.15, zy, 14.4, 4.0, 3.4, group=name)
for i in range(P["mech_trains"]):
    x0 = 46.0 + i * 8.0
    name = "Mechanical powertrain %s" % "AB"[i]
    t.box0("mswbd", x0, 0.07, 2.0, 6.0, 2.3, 1.2, group=name)
    zy = 49.0 + i * 7.0
    t.box0("pad", -9.5, 0.0, zy - 0.3, 3.8, 0.15, 3.2)
    t.box0("mxfmr", -9.0, 0.15, zy, 2.6, 2.4, 2.6, group=name)
    t.box0("pad", -28.5, 0.0, zy - 0.4, 13.4, 0.15, 3.8)
    t.box0("mgen", -28.0, 0.15, zy, 12.4, 3.6, 3.0, group=name)

# ---------------------------------------------------------------- cameras
p1 = POD_Z[0]
t.camera("site", (150, 70, -60), (40, 0, 30), "Whole site")
t.camera("building", (32, 70, -36), (32, 0, 31), "Building cutaway")
t.camera("hall", (34, 12, HZ0 - 4), (18, 1.0, HZ0 + 10), "Data hall")
t.camera("aisle", (ROW_X0 - 1.5, 2.0, p1 + HELIOS_D + 0.9), (ROW_X0 + 10, 1.4, p1 + HELIOS_D + 0.9), "Hot aisle and coolant headers")
t.camera("rack", (ROW_X0 + 4.0, 1.9, p1 - 3.0), (ROW_X0 + 6.5, 1.2, p1 + 0.4), "Helios racks")
t.camera("cdu", (8.0, 4.5, HZ0 - 3.0), (1.8, 1.4, HZ0 + 4.0), "CDU gallery")
t.camera("electrical", (-2, 14, 22), (22, 1, 6), "Electrical rooms")
t.camera("yard", (130, 30, -20), (95, 2, 25), "Dry coolers and chillers")
t.camera("plan", (40, 160, 31), (40, 0, 32), "Plan view")

# ---------------------------------------------------------------- attach BOM data, power study, export
bom_path = os.path.join(ROOT, "data", "bom-amd-helios-rd121.json")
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
power_path = os.path.join(ROOT, "data", "loadflow-amd-helios-rd121.json")
if os.path.exists(power_path):
    t.meta["power"] = json.load(open(power_path))

stats = t.write_all(os.path.join(HERE, "out"))
c = t.counts()
print("wrote twin:", stats, "| Helios racks:", c["hframe"] // 6, "| support racks:", c["suprack"], "| CDUs:", c["cdu"],
      "| fan walls:", c["fanwall"], "| RPPs:", c["rpp"], "| UPS:", c["ups"], "| IT kW: %d" % IT_KW)
