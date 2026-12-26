#!/usr/bin/env python3
"""Modular twin: Vertiv MegaMod HDX Combo, Reference Design 2 (5.2 MW, fully prefabricated, GB300 NVL72 class).

Basis: Vertiv MegaMod HDX brochure (R11/25), read in full (research/raw/34c-vertiv-megamod-hdx-text.txt), its design
specification table (p15), reference-design renderings (p14) and scalability diagrams (p16).

Confirmed by the brochure: 5.2 MW nominal IT; 72 racks, 32 of them liquid-cooled compute; four IT blocks, each two CDUs and
18 racks (8 compute) in "a footprint of three modules" with the Combo's "three-over-three module arrangement" and extended
height; data hall 478 m2 (5,145 ft2); four Power Modules (16 UPS, 4 per module, 4 to make 3, distributed redundant) with
LV switchgear, Liebert APM2 600 kW UPS, EnergyCore Li5 lithium-ion batteries, LV distribution and CRAH units; Service
Modules with RPPs, optional 480/415 V step-down transformers, split cooling units, primary fluid network piping and fire
suppression; CoolChip CDU1350; PG25 stainless secondary fluid network; perimeter chilled-water air cooling; CoolLoop Trim
Coolers (up to 3 MW, 40 C supply) for the liquid share and Liebert FIZ chillers (up to 1.6 MW) for the air share; buffer
tanks with 3 minutes of thermal backup; 5 minutes electrical backup; 13% air / 87% liquid; site area 4,200 m2 excluding
the RMU and MV transformer; scalable to 8 IT blocks (10 MW) in steps of 1.25 MW.
Estimated here: module dimensions (12 x 3.3 m, from the 478 m2 hall over 12 modules), heights, rack power split (142 kW
compute racks and 16.4 kW support racks to total 5.2 MW), positions inside the blocks, counts of Trim Coolers, FIZ
chillers and service modules, transformers and generators (not in the brochure), and the future blocks 5 to 8.

Run:  python3 twins/vertiv-megamod-hdx-combo/design.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from twinlib import Twin  # noqa: E402
from blocks import define_rack_types  # noqa: E402
from prefab import crane, define_prefab_types, finish, ghost, module, rack_facing_x, roof_fans, truck  # noqa: E402

P = dict(
    blocks=4, future_blocks=4, compute_per_block=8, support_per_block=10, cdus_per_block=2, crah_per_block=2,
    compute_kw=142.0, support_kw=16.4, power_modules=4, ups_per_module=4, ups_kw=600,
    trim_coolers=3, trim_kw=2300, fiz_chillers=2, fiz_kw=700,
    mod_l=12.0, mod_w=3.3, it_h=4.0, upper_h=2.9, pm_l=12.2, pm_w=3.6, pm_h=3.4, hot_aisle=1.5,
)
OVERRIDE = os.path.join(HERE, "params.json")
if os.path.exists(OVERRIDE):
    P.update(json.load(open(OVERRIDE)))
NB = P["blocks"]
N_C, N_S = NB * P["compute_per_block"], NB * P["support_per_block"]
IT_KW = round(N_C * P["compute_kw"] + N_S * P["support_kw"])

t = Twin("vertiv-megamod-hdx-combo", "Vertiv MegaMod HDX Combo: prefabricated AI data center, %s kW IT" % format(IT_KW, ","), meta=dict(
    subtitle="%d liquid-cooled compute racks and %d support racks in four factory-built IT blocks (three modules each, three over three), "
             "four Power Modules, two Service Module strips and Trim Cooler / FIZ heat rejection. Basis: Vertiv MegaMod HDX Combo "
             "Reference Design 2. Module sizes, rack power split and the yard are estimates; blocks 5 to 8 show the 10 MW build-out."
             % (N_C, N_S),
    params=P,
    flythrough=["site", "modules", "building", "hall", "aisle", "rack", "power", "delivery", "yard", "site"],
    layer_shots=[dict(name="layer-power", cam="building", layers=["site", "power"]),
                 dict(name="layer-cooling", cam="building", layers=["site", "liquid", "air"])],
    modular=dict(
        approach="Fully prefabricated: the data hall itself is factory-built IT modules, joined on site, with separate Power and Service Modules and packaged heat rejection.",
        phasing="Steps of one IT block (1.25 MW): 1.25, 2.5, 3.75, 5 (Reference Design 2), 7 and 10 MW (confirmed diagram). Blocks 5 to 8 are drawn as the future phase.",
        modules=[
            dict(kind="IT module, extended height (lower)", count=NB * 3, confidence="confirmed", size="about 12 x 3.3 x 4.0 m (estimate)"),
            dict(kind="IT module, upper (overhead SFN, busway, trays)", count=NB * 3, confidence="confirmed", size="about 12 x 3.3 x 2.9 m (estimate)"),
            dict(kind="Power Module (4 x 600 kW UPS, LV switchgear, Li-ion)", count=P["power_modules"], confidence="confirmed", size="about 12.2 x 3.6 x 3.4 m (estimate)"),
            dict(kind="Service Module (RPPs, step-down transformers, PFN, fire suppression)", count=6, confidence="reported", size="three per strip, about 13.2 x 3.3 m (estimate)"),
        ],
    ),
))

C, R, E = "confirmed", "reported", "estimate"
d = t.deftype
d("ground", "Site ground", "site", (0.60, 0.64, 0.56), nopick=1)
d("paving", "Paved yard", "site", (0.46, 0.47, 0.48), nopick=1)
d("pad", "Equipment pad (concrete)", "site", (0.72, 0.72, 0.70), nopick=1)
d("fence", "Perimeter security fence", "site", (0.25, 0.27, 0.30), alpha=0.35, bom="security-access", spec="site area 4,200 m2 excluding RMU and MV transformer (confirmed); the fence line is an estimate", confidence=E)
define_prefab_types(t)
d("wall", "IT module shell, extended height", "structure", (0.86, 0.88, 0.90), alpha=0.16,
  spec="three per IT block, factory-built (confirmed); about 12 x 3.3 x 4.0 m each (estimate from the 478 m2 hall)", confidence=C)
d("upper", "Upper IT module (overhead infrastructure)", "structure", (0.80, 0.82, 0.85), alpha=0.16,
  spec="Combo three-over-three arrangement (confirmed): secondary fluid network, busway, optical and copper trays; height an estimate", confidence=C)
d("zone_hall", "Data hall floor (four IT blocks, 478 m2)", "structure", (0.84, 0.85, 0.86), spec="area confirmed", confidence=C)
d("svcmod", "Vertiv Service Module", "structure", (0.62, 0.64, 0.66),
  spec="RPPs, optional 480/415 V step-down transformers, split cooling units, primary fluid network, fire suppression (confirmed contents); count and size estimates", confidence=C)
define_rack_types(t, "Liquid-cooled compute rack (drawn as GB300 NVL72)",
                  "8 per IT block (confirmed); the brochure names GB200, GB300 and Vera Rubin; 142 kW each is an estimate")
d("suprack", "Support rack (network, storage), 600 mm", "network", (0.33, 0.22, 0.50),
  spec="10 per IT block (confirmed: 18 racks, 8 compute); 2N feed (confirmed); 16.4 kW average is derived so the total is 5.2 MW", unit_kw=16.4, confidence=C)
d("containment", "Hot aisle containment", "air", (0.95, 0.75, 0.72), alpha=0.22, spec="thermal containment (confirmed); geometry an estimate", confidence=C)
d("crah", "Vertiv perimeter chilled-water unit", "air", (0.42, 0.72, 0.70), bom="crah-fan-wall", spec="perimeter CW (confirmed for RD2); two per block is an estimate", confidence=C)
d("busway", "Vertiv PowerBar iMPB busway", "power", (0.82, 0.40, 0.10), bom="busway-tapoff",
  spec="four per row, one per power path (4 to make 3 for compute, 2N for support; confirmed topology); lengths from the twin", confidence=C)
d("tapoff", "Tap-off box", "power", (0.58, 0.26, 0.06), spec="placed anywhere along the busway (confirmed); positions estimated", confidence=C)
d("pmod", "Vertiv Power Module", "power", (0.95, 0.45, 0.12), bom="lv-switchgear",
  spec="factory-built enclosure: LV switchgear, four Liebert APM2 600 kW UPS (4 to make 3), EnergyCore Li5 batteries, LV distribution, CRAH units "
       "(confirmed); four for RD2 (16 UPS, confirmed); size about 12.2 x 3.6 x 3.4 m is an estimate", unit_kw=1800, confidence=C)
d("ups", "Liebert APM2 600 kW UPS (in the Power Module)", "power", (0.86, 0.62, 0.22), bom="ups-1000kva", spec="four per Power Module, 16 in all (confirmed); up to 97% efficient", unit_kw=600, confidence=C)
d("battery", "EnergyCore Li5 lithium-ion cabinets", "power", (0.55, 0.60, 0.25), bom="ups-battery-strings", spec="5 minutes (confirmed); cabinet count an estimate", confidence=C)
d("rpp", "Remote power panel (Service Module)", "power", (0.74, 0.62, 0.42), spec="in the Service Modules (confirmed); count an estimate", confidence=C)
d("stepdown", "Step-down transformer 480/415 V", "power", (0.42, 0.52, 0.44), spec="optional, North America, for network equipment (confirmed option)", confidence=C)
d("xfmr", "MV/LV transformer, 2.5 MVA", "power", (0.42, 0.52, 0.44), bom="padmount-transformers", spec="outside the stated site area and not described; one per Power Module is an estimate", confidence=E)
d("rmu", "MV ring main unit", "power", (0.55, 0.55, 0.60), bom="mv-switchgear-15kv", spec="excluded from the stated site area (confirmed); position an estimate", confidence=C)
d("gen", "Diesel generator, about 2 MW", "power", (0.88, 0.74, 0.16), bom="diesel-gensets-2p5mw",
  spec="the brochure says the Power Module design minimises the number of gensets but gives none; four of about 2 MW is an estimate", unit_kw=2000, confidence=E)
d("cdu", "Vertiv CoolChip CDU1350", "liquid", (0.62, 0.72, 0.82), bom="cdu-inrow-1350kw",
  spec="two per IT block, N+1 (confirmed); 1,350 kW at 4 C approach, 2122 x 900 x 1243 mm, 1,086 kg wet (Vertiv CDU datasheet SL-80005, confirmed)", confidence=C)
d("tcs_s", "Secondary fluid network, supply (PG25, stainless)", "liquid", (0.20, 0.52, 0.90), shape="cyl", role="supply", spec="material and coolant confirmed; routing an estimate", confidence=C)
d("tcs_r", "Secondary fluid network, return", "liquid", (0.92, 0.40, 0.20), shape="cyl", role="return", confidence=C)
d("ht_s", "Primary fluid network (DLC), supply", "liquid", (0.10, 0.45, 0.62), shape="cyl", spec="separate PFN for DLC (confirmed); up to 40 C from the Trim Coolers", confidence=C)
d("ht_r", "Primary fluid network (DLC), return", "liquid", (0.78, 0.36, 0.18), shape="cyl", confidence=C)
d("chw_s", "Primary fluid network (air), supply", "liquid", (0.10, 0.33, 0.70), shape="cyl", spec="to perimeter units and Power Module CRAHs", confidence=C)
d("chw_r", "Primary fluid network (air), return", "liquid", (0.80, 0.28, 0.15), shape="cyl", confidence=C)
d("chiller", "Vertiv CoolLoop Trim Cooler", "liquid", (0.80, 0.85, 0.90), bom="chiller-air-cooled-3mw",
  spec="for the liquid share; up to 3 MW, 40 C supply, -20 to +55 C ambient (confirmed); three (2+1) is an estimate", confidence=C)
d("fiz", "Vertiv Liebert FIZ free-cooling chiller", "liquid", (0.76, 0.82, 0.86), bom="chiller-air-cooled-3mw",
  spec="for the air share; up to 1.6 MW, -25 to +56 C (confirmed); two (1+1) of about 0.7 MW is an estimate", confidence=C)
d("fan", "Fan", "liquid", (0.25, 0.27, 0.30), shape="cyl", nopick=1)
d("hydroframe", "Pump frame under the buffer tanks", "liquid", (0.50, 0.53, 0.56), spec="one per heat-rejection unit, as drawn in the brochure (estimate)", confidence=E)
d("hydro", "Buffer tank", "liquid", (0.66, 0.70, 0.74), alpha=0.9, bom="thermal-storage-water-tank",
  spec="buffer tanks give 3 minutes of thermal backup (confirmed); two vessels per heat-rejection unit, as drawn in the brochure (estimate)", confidence=C)

# ---------------------------------------------------------------- layout: IT blocks side by side along X, modules run along Z
ML, MWD = P["mod_l"], P["mod_w"]
BLOCK_W = 3 * MWD
HX0, HZ0 = 0.0, 0.0
SV_W = 3.3                                                          # Service Module strip width
PM_GAP = 2.0
t.box0("ground", -60, -0.30, -64, 200, 0.28, 150)
FX0, FZ0, FX1, FZ1 = -52.0, -56.0, 112.0, 80.0
for x, z, sx, sz in ((FX0, FZ0, FX1 - FX0, 0.06), (FX0, FZ1, FX1 - FX0, 0.06), (FX0, FZ0, 0.06, FZ1 - FZ0), (FX1, FZ0, 0.06, FZ1 - FZ0)):
    t.box0("fence", x, 0, z, sx, 2.6, sz)
t.box0("paving", -8, -0.02, -SV_W - PM_GAP - P["pm_l"] - 3, NB * BLOCK_W + 14, 0.03, ML + 2 * (SV_W + PM_GAP + P["pm_l"] + 3))
t.box0("zone_hall", HX0, 0.0, HZ0, NB * BLOCK_W, 0.06, ML)


def it_block(b, x0, future=False):
    name = "IT block %d" % (b + 1)
    if future:
        ghost(t, x0, HZ0, BLOCK_W, ML, P["it_h"] + P["upper_h"], "Future IT block %d (1.25 MW)" % (b + 1))
        return
    for m in range(3):
        mx = x0 + m * MWD
        module(t, "wall", mx, HZ0, ML, MWD, P["it_h"], "%s, IT module %d (lower)" % (name, m + 1), along="z", doors=0)
        t.box0("upper", mx + 0.02, P["it_h"], HZ0 + 0.02, MWD - 0.04, P["upper_h"], ML - 0.04, group="%s, IT module %d (upper)" % (name, m + 1))
    # two rows facing out to cold aisles at the outer modules, hot aisle across the middle module
    xa = x0 + MWD - 0.15                                            # row A centre (front faces -X)
    xb = x0 + 2 * MWD + 0.15                                        # row B centre (front faces +X)
    hx0, hx1 = xa + 0.6, xb - 0.6
    z0 = HZ0 + 1.6
    kinds = ["sup", "sup", "c", "c", "c", "c", "sup", "sup", "sup"]   # 9 per row: 4 compute, 5 support
    nc = ns = 0
    for xc, f, rn in ((xa, -1, "A"), (xb, +1, "B")):
        tag = "%s, row %s" % (name, rn)
        for n, k in enumerate(kinds):
            zc = z0 + n * 0.6 + 0.3
            if k == "c":
                nc += 1
                g = "%s, compute rack %d" % (tag, nc)
                rack_facing_x(t, xc, zc, f, g)
                rear = xc - f * 0.6
                hxc = (hx0 + hx1) / 2
                t.pipe("tcs_s", (rear, 2.45, zc - 0.2), (hxc - 0.25, 2.45, zc - 0.2), 0.05, group=g)
                t.pipe("tcs_r", (rear, 2.55, zc + 0.2), (hxc + 0.25, 2.55, zc + 0.2), 0.05, group=g)
            else:
                ns += 1
                t.box0("suprack", xc - 0.57, 0.25, zc - 0.28, 1.14, 2.19, 0.56, group="%s, support rack %d" % (tag, ns))
            for j in range(4):
                t.box("tapoff", xc - 0.3 + j * 0.2, 2.75, zc, 0.13, 0.13, 0.2, group=tag)
        for j in range(4):
            t.box("busway", xc - 0.3 + j * 0.2, 2.92, z0 + 2.7, 0.11, 0.14, 5.6, group=tag + ", busway %s" % "ABCD"[j])
    t.box0("containment", hx0, 2.5, z0, hx1 - hx0, 1.4, 5.4, group=name + ", hot aisle")
    hxc = (hx0 + hx1) / 2
    t.pipe("tcs_s", (hxc - 0.25, 2.45, z0), (hxc - 0.25, 2.45, HZ0 + ML - 3.2), 0.14, group=name)
    t.pipe("tcs_r", (hxc + 0.25, 2.55, z0), (hxc + 0.25, 2.55, HZ0 + ML - 3.2), 0.14, group=name)
    for i in range(P["cdus_per_block"]):                            # CDUs at the south end of the block
        cx = x0 + 1.4 + i * 4.6
        g = "%s, CDU %d" % (name, i + 1)
        t.box0("cdu", cx, 0.25, HZ0 + ML - 2.6, 1.243, 2.122, 0.9, group=g)
        t.pipe("tcs_s", (cx + 0.6, 2.37, HZ0 + ML - 2.2), (cx + 0.6, 3.4, HZ0 + ML - 2.2), 0.12, group=g)
        t.pipe("ht_s", (cx + 0.3, 2.37, HZ0 + ML - 2.4), (cx + 0.3, 4.6, HZ0 + ML - 2.4), 0.12, group=g)
        t.pipe("ht_r", (cx + 0.9, 2.37, HZ0 + ML - 2.4), (cx + 0.9, 4.9, HZ0 + ML - 2.4), 0.12, group=g)
    t.pipe("tcs_s", (hxc - 0.25, 2.45, HZ0 + ML - 3.2), (hxc - 0.25, 3.4, HZ0 + ML - 3.2), 0.14, group=name)
    for i in range(P["crah_per_block"]):                            # perimeter units at the north end
        g = "%s, perimeter unit %d" % (name, i + 1)
        t.box0("crah", x0 + 0.5 + i * 6.3, 0.25, HZ0 + 0.2, 2.2, 2.0, 0.9, group=g)
        t.pipe("chw_s", (x0 + 1.0 + i * 6.3, 2.25, HZ0 + 0.6), (x0 + 1.0 + i * 6.3, 4.6, HZ0 + 0.6), 0.1, group=g)


for b in range(NB + P["future_blocks"]):
    it_block(b, HX0 + b * BLOCK_W, future=b >= NB)
X_END = HX0 + NB * BLOCK_W
X_FUT = HX0 + (NB + P["future_blocks"]) * BLOCK_W

# service module strips along the north and south long sides (three modules each)
for side, z0 in (("north", HZ0 - SV_W), ("south", HZ0 + ML)):
    for i in range(3):
        sx = HX0 + i * (X_END / 3)
        g = "Service Module, %s %d" % (side, i + 1)
        module(t, "svcmod", sx, z0, X_END / 3, SV_W, P["it_h"], g, doors=2)
        for r in range(2):
            t.box0("rpp", sx + 2.0 + r * 4.5, 0.25, z0 + 0.4, 1.0, 2.0, 0.6, group=g)
        t.box0("stepdown", sx + 10.0, 0.25, z0 + 0.4, 1.4, 1.8, 1.2, group=g)
    ghost(t, X_END, z0, X_FUT - X_END, SV_W, P["it_h"], "Future Service Module extension (%s)" % side)
t.pipe("ht_s", (HX0 + 1.7, 4.6, HZ0 + ML + 1.0), (X_END + 6.0, 4.6, HZ0 + ML + 1.0), 0.3)
t.pipe("ht_r", (HX0 + 2.3, 4.9, HZ0 + ML + 1.5), (X_END + 6.6, 4.9, HZ0 + ML + 1.5), 0.3)
t.pipe("chw_s", (HX0 + 1.0, 4.6, HZ0 - 1.5), (X_END + 6.0, 4.6, HZ0 - 1.5), 0.2)
t.pipe("chw_r", (HX0 + 1.6, 4.9, HZ0 - 2.0), (X_END + 6.6, 4.9, HZ0 - 2.0), 0.2)
for b in range(NB):
    x = HX0 + b * BLOCK_W
    for xx, key, y in ((x + 1.7, "ht_s", 4.6), (x + 2.3, "ht_r", 4.9)):
        t.pipe(key, (xx, y, HZ0 + ML - 2.4), (xx, y, HZ0 + ML + (1.0 if key == "ht_s" else 1.5)), 0.14)
    t.pipe("chw_s", (x + 1.0, 4.6, HZ0 + 0.6), (x + 1.0, 4.6, HZ0 - 1.5), 0.12)

# ---------------------------------------------------------------- Power Modules: two beyond each Service Module strip (p16 diagram)
PL, PW, PH = P["pm_l"], P["pm_w"], P["pm_h"]
pm_slots = [(2.0, "north"), (X_END / 2 + 2.0, "north"), (2.0, "south"), (X_END / 2 + 2.0, "south")]
for i, (x0, side) in enumerate(pm_slots[:P["power_modules"]]):
    z0 = HZ0 - SV_W - PM_GAP - PL if side == "north" else HZ0 + ML + SV_W + PM_GAP
    name = "Power Module %s" % "ABCD"[i]
    t.box0("pad", x0 - 0.4, 0.0, z0 - 0.4, PW + 0.8, 0.15, PL + 0.8)
    module(t, "pmod", x0, z0, PL, PW, PH, name, along="z", doors=3)
    for u in range(P["ups_per_module"]):
        t.box0("ups", x0 + PW - 0.06, 0.5, z0 + 1.0 + u * 2.0, 0.1, 2.0, 1.6, group=name)
    for b in range(3):
        t.box0("battery", x0 + PW - 0.06, 0.5, z0 + 9.0 + b * 1.0, 0.1, 2.0, 0.8, group=name)
    roof_fans(t, "fan", x0 + 0.4, z0 + 1, PW - 0.8, PL - 2, PH, 1, 3, 0.8, name)
    zf = z0 + PL if side == "north" else z0
    t.box0("busway", x0 + 1.2, 3.0, min(zf, HZ0 - SV_W if side == "north" else HZ0 + ML + SV_W), 0.4, 0.2, PM_GAP, group=name + " feeder")
    # MV transformer and generator outboard of each Power Module
    zx = z0 - 5.5 if side == "north" else z0 + PL + 1.5
    t.box0("pad", x0 - 0.4, 0.0, zx - 0.3, 4.0, 0.15, 3.6)
    t.box0("xfmr", x0, 0.15, zx, 3.0, 2.4, 3.0, group=name + " transformer")
    t.box0("pad", x0 + 7.6, 0.0, z0 - 0.4, 4.0, 0.15, 13.2)
    t.box0("gen", x0 + 8.0, 0.15, z0, 3.0, 3.6, 12.2, group=name + " generator")
    ghost(t, X_END + 2.0 + (i % 2) * X_END / 2, z0, PL, PW, PH, "Future Power Module %s" % "EFGH"[i], along="z")
t.box0("pad", -9.0, 0.0, HZ0 + 2.0, 3.4, 0.15, 3.0)
t.box0("rmu", -8.8, 0.15, HZ0 + 2.2, 3.0, 2.2, 2.6, group="MV ring main unit")

# ---------------------------------------------------------------- heat rejection east of the hall (built phase), hydro frames
YX = X_FUT + 6.0
units = [("chiller", "Trim Cooler %d" % (i + 1)) for i in range(P["trim_coolers"])] + [("fiz", "FIZ chiller %d" % (i + 1)) for i in range(P["fiz_chillers"])]
for i, (key, g) in enumerate(units):
    z = -8.0 + i * 6.0
    t.box0("pad", YX - 0.5, 0.0, z - 0.4, 13.0, 0.15, 3.2)
    t.box0(key, YX, 0.15, z, 12.0, 2.6, 2.4, group=g)
    for a in range(6):
        for b in range(2):
            t.cyl("fan", YX + 1.0 + a * 2.0, 2.85, z + 0.6 + b * 1.2, 1.0, 0.2, group=g)
    t.box0("hydroframe", YX - 4.8, 0.15, z, 4.0, 0.3, 2.4, group=g + " pump and buffer tanks")
    for v in range(2):
        t.cyl("hydro", YX - 3.8 + v * 2.0, 2.4, z + 1.2, 1.1, 4.2, group=g + " pump and buffer tanks")
    key_s, key_r = ("ht_s", "ht_r") if key == "chiller" else ("chw_s", "chw_r")
    t.pipe(key_s, (YX - 6.0, 4.6 if key == "chiller" else 4.6, z + 0.8), (YX - 0.8, 4.6, z + 0.8), 0.16, group=g)
    t.pipe(key_r, (YX - 6.6, 4.9, z + 1.6), (YX - 0.8, 4.9, z + 1.6), 0.16, group=g)
t.pipe("ht_s", (X_END + 6.0, 4.6, HZ0 + ML + 1.0), (YX - 6.0, 4.6, HZ0 + ML + 1.0), 0.3)
t.pipe("ht_r", (X_END + 6.6, 4.9, HZ0 + ML + 1.5), (YX - 6.6, 4.9, HZ0 + ML + 1.5), 0.3)
t.pipe("ht_s", (YX - 6.0, 4.6, -7.2), (YX - 6.0, 4.6, HZ0 + ML + 1.0), 0.3)
t.pipe("ht_r", (YX - 6.6, 4.9, -6.4), (YX - 6.6, 4.9, HZ0 + ML + 1.5), 0.3)
t.pipe("chw_s", (X_END + 6.0, 4.6, HZ0 - 1.5), (X_END + 6.0, 4.6, 22.0), 0.2)
t.pipe("chw_r", (X_END + 6.6, 4.9, HZ0 - 2.0), (X_END + 6.6, 4.9, 22.8), 0.2)
t.pipe("chw_s", (X_END + 6.0, 4.6, 22.0), (YX - 0.8, 4.6, 22.0), 0.2)
t.pipe("chw_r", (X_END + 6.6, 4.9, 22.8), (YX - 0.8, 4.9, 22.8), 0.2)

# ---------------------------------------------------------------- delivery
t.box0("paving", -48, -0.02, 50, 44, 0.03, 12)
truck(t, -46.0, 54.0, 16.0, "Delivery: IT module on a lowboy trailer", ("IT module", ML, MWD * 0.75, P["it_h"] * 0.9))
truck(t, -46.0, 58.5, 16.0, "Delivery: Power Module on a lowboy trailer", ("Power Module", PL, PW * 0.7, PH * 0.9))
crane(t, -20.0, 56.0, 30.0, "Mobile crane for setting modules")

# ---------------------------------------------------------------- cameras
t.camera("site", (130, 80, -90), (35, 0, 6), "Whole site, built blocks and the 10 MW build-out")
t.camera("modules", (-14, 22, -30), (12, 2, 0), "IT blocks, Service Modules and Power Modules")
t.camera("building", (22, 48, -24), (20, 0, 6), "Module cutaway")
t.camera("hall", (BLOCK_W * 1.5 - 1.0, 3.5, HZ0 + 0.6), (BLOCK_W * 1.5 + 1.5, 1.0, HZ0 + 9.0), "Inside an IT block")
t.camera("aisle", (BLOCK_W / 2, 1.8, HZ0 + 0.8), (BLOCK_W / 2, 1.4, HZ0 + 8.0), "Hot aisle in an IT block")
t.camera("rack", (0.8, 1.8, HZ0 + 0.6), (MWD - 0.7, 1.2, HZ0 + 3.5), "Compute racks")
t.camera("power", (-6, 9, -26), (6, 1.5, -16), "Power Modules")
t.camera("delivery", (-6, 14, 72), (-34, 2, 56), "Module delivery and crane")
t.camera("yard", (YX + 26, 18, -24), (YX + 4, 2, 6), "Trim Coolers and FIZ chillers")
t.camera("plan", (35, 170, 10), (35, 0, 11), "Plan view")

stats = finish(t, ROOT, HERE)
c = t.counts()
print("wrote twin:", stats, "| compute racks:", c["compute"] // 18, "| support racks:", c["suprack"], "| CDUs:", c["cdu"],
      "| power modules:", c["pmod"], "| UPS:", c["ups"], "| IT kW: %d" % IT_KW)
