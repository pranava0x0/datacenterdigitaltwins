#!/usr/bin/env python3
"""Canonical twin #1: NVIDIA GB300 NVL72 AI data hall, 7,536 kW IT.

Basis: Schneider Electric EcoStruxure Reference Design 110 (IEC, Tier III, three 1,152-GPU clusters)
populated with the NVIDIA / Lenovo GB300 NVL72 rack specification.
Parameter sources and confidence: research/adjudicated/01-designs-adjudicated.md.

Confirmed by the source documents: rack counts and power, pod composition, busway and feeds per rack,
power trains (transformers, generators, UPS, switchboards), loop temperatures, fan-wall and CDU counts,
thermal storage volume, IT floor area and overall area, total cooling capacity (8,315 kW), equipment
families, and the hall arrangement in the "Data Hall Layout" diagram (fan walls at both row ends, the
nine CDUs in a line behind one set of fan walls).
Estimated here (flagged on each part): rooms outside the hall and building proportions, CDU rating,
chiller counts and the split of capacity between the two loops, U positions inside the rack, pipe and
busway routing, MV switching.

Run:  python3 twins/gb300-nvl72-hall/design.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from twinlib import Twin  # noqa: E402
from blocks import BASE, TRAY_D, TRAY_W, define_rack_types, nvl72_rack  # noqa: E402

# ---------------------------------------------------------------- parameters
P = dict(
    pods=3, it_racks_per_row=8, net_racks_per_row=8,       # 2 rows per pod: NET x4, gap, IT x8, gap, NET x4
    rack_w=0.600, rack_d=1.200, rack_h=2.294,              # 1068 mm frame, 1200 mm with extension
    rack_kw=142.0, net_rack_kw=15.0, liquid_frac=0.87,
    cdus_per_pod=3, cdu_kw=1000,
    fan_walls=6,
    it_trains=4, ups_per_train=3, ups_kw=1000, it_xfmr_mva=3.0, it_gen_mw=3.0,
    mech_trains=2, mech_xfmr_mva=2.5, mech_gen_mw=2.0, mech_ups_kw=200,
    ht_chillers=6, ht_chiller_kw=1310, lt_chillers=3, lt_chiller_kw=885,    # duty units: 5 x 1,310 + 2 x 885 = 8,320 kW (published total 8,315)
    storage_tanks=2, storage_m3_each=28.4,
    hot_aisle=2.0, cold_aisle=1.8,
    tcs_c=[40, 50], ht_c=[37, 47], lt_c=[23, 33],
    flow_table=[[25, 59], [30, 71], [35, 89], [40, 119], [45, 177]],   # supply C -> L/min per rack (OEM table)
)
OVERRIDE = os.path.join(HERE, "params.json")
if os.path.exists(OVERRIDE):
    P.update(json.load(open(OVERRIDE)))

U = 0.04445
ROWS = P["pods"] * 2
N_IT = ROWS * P["it_racks_per_row"]
N_NET = ROWS * P["net_racks_per_row"]
IT_KW = N_IT * P["rack_kw"] + N_NET * P["net_rack_kw"]

t = Twin("gb300-nvl72-hall", "NVIDIA GB300 NVL72 AI data hall, %s kW IT" % format(int(IT_KW), ","), meta=dict(
    subtitle="%d NVL72 racks (%s GPUs) and %d network racks in %d pods. Basis: Schneider Electric Reference Design 110." % (
        N_IT, format(N_IT * 72, ","), N_NET, P["pods"]),
    params=P,
    model=dict(compute_racks=N_IT, rack_kw_max=P["rack_kw"], liquid_frac=P["liquid_frac"], flow_table=P["flow_table"],
               other_it_kw=N_NET * P["net_rack_kw"], cdu_approach_k=3, lt_supply_c=P["lt_c"][0], free_approach_k=10,
               pump_overhead=0.012, free_fan_overhead=0.012, ht_chiller_cop=9.0, lt_chiller_cop=5.0,
               fanwall_overhead=0.035, elec_loss_frac=0.04, misc_frac=0.01,
               defaults=dict(supply_c=40, ambient_c=12),
               note="Rack flow follows the OEM flow-versus-supply-temperature table; temperature rise is Q = m*cp*dT. "
                    "Chiller COPs, fan and pump overheads and the 4% electrical loss are planning assumptions tuned to "
                    "reproduce the reference design's annualised PUE of about 1.09 in a Paris climate. They are not measured values."),
    flythrough=["site", "cooling-yard", "building", "hall", "cold-aisle", "rack", "tray", "hot-aisle", "cdu-gallery",
                "electrical", "power-yard", "site"],
    layer_shots=[
        dict(name="layer-power", cam="building", layers=["site", "power"]),
        dict(name="power-one-train-out", cam="building", layers=["site", "power"], power_case=1),
        dict(name="layer-cooling", cam="building", layers=["site", "liquid", "air"]),
        dict(name="layer-it-network", cam="hall", layers=["it", "network", "detail"]),
    ],
))

# ---------------------------------------------------------------- component types
C, R, E = "confirmed", "reported", "estimate"
d = t.deftype
# site
d("ground", "Site ground", "site", (0.60, 0.64, 0.56), nopick=1)
d("paving", "Paved yard and roads", "site", (0.46, 0.47, 0.48), nopick=1)
d("pad", "Equipment pad (concrete)", "site", (0.72, 0.72, 0.70), nopick=1)
d("fence", "Perimeter security fence", "site", (0.25, 0.27, 0.30), alpha=0.35, bom="security-access", confidence=E)
d("guard", "Guard house and vehicle gate", "site", (0.80, 0.80, 0.78), bom="security-access", confidence=E)
d("firetank", "Fire water tank", "site", (0.70, 0.30, 0.25), shape="cyl", bom="fire-suppression", confidence=E)
# structure
d("slab", "Floor slab (slab on grade)", "structure", (0.78, 0.78, 0.76), bom="slab-foundations", nopick=1, confidence=E)
d("wall", "Building shell (precast / tilt-up)", "structure", (0.72, 0.75, 0.79), alpha=0.14, bom="building-shell-core",
  spec="3,454 m2 overall (confirmed); 64 x 54 m proportions are an estimate", confidence=E)
d("partition", "Interior partition", "structure", (0.75, 0.78, 0.82), alpha=0.12, nopick=1, bom="cages-partitions")
d("column", "Structural steel column", "structure", (0.50, 0.52, 0.55), bom="building-shell-core", confidence=E)
d("zone_hall", "Data hall floor, 510 m2", "structure", (0.84, 0.85, 0.86), nopick=1)
d("zone_elec", "Electrical room floor", "structure", (0.86, 0.80, 0.66), nopick=1)
d("zone_mech", "Mechanical room floor", "structure", (0.70, 0.80, 0.86), nopick=1)
d("zone_office", "Office, NOC and staging floor", "structure", (0.80, 0.84, 0.78), nopick=1)
d("light", "LED aisle lighting", "structure", (1.0, 0.98, 0.85), bom="lighting", confidence=E)
d("crate", "Rack shipping crate (staging)", "structure", (0.72, 0.60, 0.42), confidence=E)
d("dock", "Loading dock door", "structure", (0.40, 0.44, 0.50), confidence=E)
# IT
define_rack_types(t)        # frame, trays, blanks, OOB switch, power shelves, rack busbar, manifolds (tools/blocks.py)
# network
d("netrack", "Network rack, 15 kW air cooled", "network", (0.33, 0.22, 0.50), bom="quantum-x800-q3400",
  spec="NetShelter SX; InfiniBand / Ethernet leaf and spine, storage, management; 16 per pod", unit_kw=15, confidence=C)
d("fibertray", "Fibre raceway", "network", (0.98, 0.82, 0.10), bom="fibre-tray-raceway", confidence=E)
d("mmr", "Meet-me room rack (carrier fibre)", "network", (0.40, 0.30, 0.55), bom="structured-cabling-panels", confidence=E)
# power
d("busway", "Overhead busway, 800 A, 400 V", "power", (0.82, 0.40, 0.10), bom="busway-tapoff", spec="Canalis KS; 4 per row (A/B/C/D), one per power train", confidence=C)
d("tapoff", "Busway tap-off, 63 A three-phase", "power", (0.58, 0.26, 0.06), bom="rack-power-whips", spec="8 feeds per NVL72 rack, 2 per busway", confidence=C)
d("feeder", "Busway feeder from electrical room", "power", (0.70, 0.34, 0.10), bom="busway-tapoff", spec="routing is an estimate", confidence=E)
d("ups", "IT UPS, 1,000 kW", "power", (0.86, 0.62, 0.22), bom="ups-1000kva", spec="Galaxy VXL; 3 in parallel per power train; 12 total, 3+1 distributed redundant", unit_kw=1000, confidence=C)
d("battery", "Lithium-ion battery cabinet", "power", (0.55, 0.60, 0.25), bom="ups-battery-strings", spec="5 minutes of runtime; cabinet count is an estimate", confidence=E)
d("swbd", "Main switchboard, 5,000 A, 66 kA", "power", (0.62, 0.52, 0.36), bom="lv-switchgear", spec="Okken; one line-up per IT power train", confidence=C)
d("dist", "UPS output distribution section, 5,000 A", "power", (0.74, 0.62, 0.42), bom="lv-switchgear", confidence=C)
d("ats", "Automatic transfer switch", "power", (0.80, 0.70, 0.45), bom="static-transfer-switch", spec="one per power train", confidence=C)
d("mswbd", "Mechanical switchboard, 3,200 A", "power", (0.58, 0.55, 0.42), bom="lv-switchgear", spec="2N, one per mechanical power train", confidence=C)
d("mechups", "Mechanical UPS, 200 kW", "power", (0.70, 0.58, 0.30), bom="facility-ups-240kva", spec="Galaxy VL; keeps CDUs and pumps running for 5 minutes", unit_kw=200, confidence=C)
d("xfmr", "MV/LV transformer, 3 MVA (IT)", "power", (0.42, 0.52, 0.44), bom="padmount-transformers", spec="one per IT power train", confidence=C)
d("mxfmr", "MV/LV transformer, 2.5 MVA (mechanical)", "power", (0.46, 0.56, 0.50), bom="padmount-transformers", confidence=C)
d("gen", "Standby generator, 3 MW (IT)", "power", (0.88, 0.74, 0.16), bom="diesel-gensets-2p5mw", spec="one per IT power train", unit_kw=3000, confidence=C)
d("mgen", "Standby generator, 2 MW (mechanical)", "power", (0.82, 0.70, 0.22), bom="diesel-gensets-2p5mw", unit_kw=2000, confidence=C)
d("gentank", "Generator sub-base fuel tank", "power", (0.35, 0.36, 0.38), bom="fuel-tanks", spec="tank size is a site design option", confidence=E)
d("stack", "Generator exhaust stack", "power", (0.30, 0.30, 0.32), shape="cyl", nopick=1)
d("rmu", "MV ring-main unit", "power", (0.50, 0.58, 0.62), bom="mv-switchgear-15kv", spec="one per transformer; MV level not stated in the reference design", confidence=E)
d("mvgear", "Utility MV intake switchgear", "power", (0.58, 0.60, 0.50), bom="mv-switchgear-15kv", spec="6 utility feeds: 4 IT, 2 mechanical (confirmed); building is an estimate", confidence=E)
d("duct", "MV duct bank (shown at grade)", "power", (0.80, 0.35, 0.20), bom="mv-hv-cable", confidence=E)
# liquid
d("cdu", "Liquid-to-liquid CDU", "liquid", (0.62, 0.72, 0.82), bom="cdu-inrow-1350kw",
  spec="Motivair floor-mounted MCDU; 3 per pod, 2 duty + 1 standby (confirmed); about 1,000 kW each (estimate)", confidence=C)
d("tcs_s", "Technology cooling loop supply, 40 C", "liquid", (0.20, 0.52, 0.90), shape="cyl", bom="secondary-loop-piping", role="supply", confidence=C)
d("tcs_r", "Technology cooling loop return, 50 C", "liquid", (0.92, 0.40, 0.20), shape="cyl", bom="secondary-loop-piping", role="return", confidence=C)
d("ht_s", "High-temperature loop supply, 37 C", "liquid", (0.10, 0.33, 0.70), shape="cyl", bom="yard-underground-piping", role="supply", confidence=C)
d("ht_r", "High-temperature loop return, 47 C", "liquid", (0.80, 0.28, 0.15), shape="cyl", bom="yard-underground-piping", role="return", confidence=C)
d("lt_s", "Low-temperature loop supply, 23 C", "liquid", (0.30, 0.74, 0.86), shape="cyl", bom="yard-underground-piping", confidence=C)
d("lt_r", "Low-temperature loop return, 33 C", "liquid", (0.88, 0.62, 0.38), shape="cyl", bom="yard-underground-piping", confidence=C)
d("pump", "Loop pump", "liquid", (0.25, 0.50, 0.55), bom="primary-chw-pumps", confidence=E)
d("tank", "Thermal storage tank, 28 m3", "liquid", (0.55, 0.68, 0.78), shape="cyl", bom="thermal-storage-water-tank",
  spec="56.8 m3 combined, 5 minutes of ride-through (confirmed); split into two tanks is an estimate", confidence=C)
d("skid", "Water treatment and fill skid", "liquid", (0.50, 0.62, 0.60), bom="water-treatment-filtration", confidence=E)
d("htchiller", "High-temperature chiller with free cooling", "liquid", (0.80, 0.85, 0.90), bom="chiller-air-cooled-3mw",
  spec="Uniflair EHT XRAF, air cooled, N+1 (confirmed); 6 x about 1,310 kW is an estimate that fits the published 8,315 kW total", confidence=E)
d("ltchiller", "Low-temperature chiller with free cooling", "liquid", (0.70, 0.80, 0.88), bom="chiller-air-cooled-3mw",
  spec="Uniflair XRAF, air cooled, N+1 (confirmed); 3 x about 885 kW is an estimate that fits the published 8,315 kW total", confidence=E)
d("fan", "Chiller fan", "liquid", (0.25, 0.27, 0.30), shape="cyl", nopick=1)
# air
d("fanwall", "Fan wall", "air", (0.42, 0.72, 0.70), bom="crah-fan-wall", spec="Uniflair FWCV; 6 units, N+1, 3 at each end of the rows; 28 C supply air", confidence=C)
d("contain", "Ducted hot-aisle containment", "air", (0.55, 0.80, 0.85), alpha=0.20, bom="aisle-containment", spec="2 m hot aisle, return to ceiling plenum", confidence=C)
# tray internals
d("t_base", "Compute tray chassis", "detail", (0.55, 0.57, 0.60), bom="tray-chassis", confidence=R)
d("t_board", "Compute board: 1 Grace CPU + 2 B300 GPUs", "detail", (0.05, 0.30, 0.16), bom="bianca-board-pcb", confidence=R)
d("t_gpu", "B300 GPU under cold plate", "detail", (0.80, 0.52, 0.25), bom="b300-gpu-module", spec="Blackwell Ultra, 288 GB HBM3e", confidence=C)
d("t_cpu", "Grace CPU under cold plate", "detail", (0.72, 0.60, 0.40), bom="grace-cpu", confidence=C)
d("t_ssd", "E1.S NVMe SSD", "detail", (0.20, 0.22, 0.50), bom="e1s-ssd", confidence=C)
d("t_nic", "ConnectX-8 SuperNIC, 800 Gb/s", "detail", (0.48, 0.25, 0.75), bom="connectx-8-supernic", confidence=C)
d("t_dpu", "BlueField-3 DPU", "detail", (0.30, 0.55, 0.75), bom="bluefield-3-dpu", confidence=C)
d("t_pwr", "Tray power board and busbar clip", "detail", (0.93, 0.55, 0.08), bom="tray-power-connectors", confidence=R)
d("t_hose_s", "Tray coolant line, supply", "detail", (0.15, 0.45, 0.85), shape="cyl", bom="tray-hoses-fittings", confidence=R)
d("t_hose_r", "Tray coolant line, return", "detail", (0.90, 0.35, 0.18), shape="cyl", bom="tray-hoses-fittings", confidence=R)
d("t_nvl", "NVLink backplane connector", "detail", (0.80, 0.50, 0.22), bom="nvlink-compute-cables", confidence=R)

# ---------------------------------------------------------------- envelope and rooms
BX0, BX1, BZ0, BZ1, BH = 0.0, 64.0, 0.0, 54.0, 8.0          # 64 x 54 m = 3,456 m2
HX0, HX1, HZ0 = 20.0, 45.0, 17.0                             # hall 25 x 20.4 m = 510 m2
RD, RW, RH = P["rack_d"], P["rack_w"], P["rack_h"]
POD_W = 2 * RD + P["hot_aisle"]
HZ1 = HZ0 + P["pods"] * POD_W + (P["pods"] + 1) * P["cold_aisle"]
GX1 = HX1 + 4.0                                              # CDU gallery behind the east fan walls, at the row ends
TCS_S_Y, TCS_R_Y = 4.40, 4.72                                # TCS mains run above the fan walls
t.box0("ground", -60, -0.30, -34, 180, 0.28, 116)
t.box0("paving", -40, -0.02, -24, 150, 0.03, 20)
t.box0("paving", 66, -0.02, -2, 36, 0.03, 44)
t.box0("paving", -30, -0.02, -2, 28, 0.03, 52)
t.box0("paving", 28, -0.02, 55, 36, 0.03, 16)
t.box0("slab", BX0, 0.0, BZ0, BX1 - BX0, 0.06, BZ1 - BZ0)
t.box0("zone_hall", HX0, 0.06, HZ0, HX1 - HX0, 0.01, HZ1 - HZ0)
t.box0("zone_mech", HX1, 0.06, HZ0, GX1 - HX1, 0.01, HZ1 - HZ0)
t.box0("zone_elec", 2.0, 0.06, 8.0, 16.0, 0.01, 38.0)
t.box0("zone_elec", 50.0, 0.06, 17.0, 12.5, 0.01, 20.0)
t.box0("zone_mech", 50.0, 0.06, 38.0, 12.5, 0.01, 13.0)
t.box0("zone_office", 2.0, 0.06, 0.4, 60.0, 0.01, 7.2)
Wt = 0.25
for (x, z, sx, sz) in [(BX0, BZ0, BX1 - BX0, Wt), (BX0, BZ1 - Wt, BX1 - BX0, Wt), (BX0, BZ0, Wt, BZ1 - BZ0), (BX1 - Wt, BZ0, Wt, BZ1 - BZ0)]:
    t.box0("wall", x, 0, z, sx, BH, sz)
for (x, z, sx, sz) in [(HX0 - 0.12, HZ0, 0.12, HZ1 - HZ0), (HX1, HZ0, 0.12, HZ1 - HZ0), (GX1, HZ0, 0.12, HZ1 - HZ0),
                       (HX0, HZ0 - 0.12, GX1 - HX0, 0.12), (HX0, HZ1, GX1 - HX0, 0.12), (2.0, 7.8, 60.0, 0.12)]:
    t.box0("partition", x, 0, z, sx, 5.2, sz)
for x in (0.3, 16.0, 32.0, 48.0, 63.7):
    for z in (0.3, 13.5, 27.0, 40.5, 53.7):
        if HX0 - 0.5 < x < GX1 + 0.5 and HZ0 - 0.5 < z < HZ1 + 0.5:
            continue
        t.box("column", x, BH / 2, z, 0.35, BH, 0.35)
for (x, z, sx, sz) in [(-56, -30, 172, 0.1), (-56, 78, 172, 0.1), (-56, -30, 0.1, 108), (116, -30, 0.1, 108)]:
    t.box0("fence", x, 0, z, sx, 2.6, sz)
t.box0("guard", 26, 0, -29, 5, 3, 3.5)
t.cyl("firetank", -44, 4.0, 68, 8.0, 8.0)
for i in range(6):
    t.box0("mmr", 23.0 + i * 0.8, 0.07, 3.0, 0.6, 2.2, 1.1, group="Meet-me room A")
    t.box0("mmr", 38.0 + i * 0.8, 0.07, 3.0, 0.6, 2.2, 1.1, group="Meet-me room B")
for i in range(6):
    t.box0("crate", 50.0 + (i % 3) * 1.6, 0.07, 1.6 + (i // 3) * 2.4, 0.9, 2.5, 1.5, group="Staging and integration")
for x in (51.0, 55.0, 59.0):
    t.box0("dock", x, 0.0, -0.05, 2.6, 3.4, 0.12)

# ---------------------------------------------------------------- rack builder
HERO = None


def rack(xc, zc, f, label, hero=False):
    """NVL72 rack from tools/blocks.py; the hero rack shows one compute tray pulled out with its lid off."""
    nvl72_rack(t, xc, zc, f, label, RW, RD, RH, hero=(lambda y, front: hero_tray(xc, y, front, f, label)) if hero else None)


def hero_tray(xc, y, front, f, label):
    """One compute tray pulled forward on its rails with the lid off."""
    global HERO
    pull = 0.60
    zc = front + f * (pull - TRAY_D / 2)
    HERO = (xc, y, zc, f)
    g = label + ", compute tray 9 (pulled out)"
    t.box("t_base", xc, y - U * 0.42, zc, TRAY_W, 0.004, TRAY_D, group=g)
    for sx in (-1, 1):
        t.box("t_base", xc + sx * (TRAY_W / 2), y - U * 0.1, zc, 0.004, U * 0.7, TRAY_D, group=g)
        bx = xc + sx * 0.132
        t.box("t_board", bx, y - U * 0.36, zc - f * 0.10, 0.245, 0.003, 0.46, group=g)
        t.box("t_cpu", bx, y - U * 0.12, zc + f * 0.02, 0.085, 0.018, 0.085, group=g)
        for gx in (-0.058, 0.058):
            t.box("t_gpu", bx + gx, y - U * 0.12, zc - f * 0.17, 0.095, 0.018, 0.095, group=g)
        t.pipe("t_hose_s", (bx - 0.108, y - U * 0.05, zc - f * 0.36), (bx - 0.108, y - U * 0.05, zc + f * 0.05), 0.010, group=g)
        t.pipe("t_hose_r", (bx + 0.108, y - U * 0.05, zc - f * 0.36), (bx + 0.108, y - U * 0.05, zc + f * 0.05), 0.010, group=g)
        t.box("t_nvl", bx, y - U * 0.15, zc - f * (TRAY_D / 2 - 0.03), 0.20, 0.022, 0.04, group=g)
    fz = zc + f * (TRAY_D / 2 - 0.07)
    for i in range(8):
        t.box("t_ssd", xc - 0.235 + i * 0.022, y - U * 0.12, fz, 0.012, 0.030, 0.112, group=g)
    for i in range(4):
        t.box("t_nic", xc - 0.03 + i * 0.058, y - U * 0.18, fz, 0.048, 0.018, 0.13, group=g)
    t.box("t_dpu", xc + 0.225, y - U * 0.18, fz, 0.05, 0.018, 0.13, group=g)
    t.box("t_pwr", xc, y - U * 0.2, zc - f * (TRAY_D / 2 - 0.10), 0.10, 0.02, 0.07, group=g)


# ---------------------------------------------------------------- data hall: pods
half_net = P["net_racks_per_row"] // 2
ROW_LEN = (P["it_racks_per_row"] + P["net_racks_per_row"] + 2) * RW          # 18 positions = 10.8 m
ROW_X0 = HX0 + (HX1 - HX0 - ROW_LEN) / 2
ROW_X1 = ROW_X0 + ROW_LEN
BUS_DZ = (-0.15, 0.05, 0.25, 0.45)                                           # busways A-D above each row
FEED_X = HX0 - 1.0                                                           # feeder trunks west of the hall
row_index = 0
for k in range(P["pods"]):
    z0 = HZ0 + P["cold_aisle"] + k * (POD_W + P["cold_aisle"])
    main_x = ROW_X1 + 0.5                                                    # this pod's TCS mains leave the east end of the rows
    for (rn, zc, f) in (("A", z0 + RD / 2, -1), ("B", z0 + RD + P["hot_aisle"] + RD / 2, +1)):
        tag = "Pod %d, row %s" % (k + 1, rn)
        rear = zc - f * RD / 2
        x = ROW_X0
        seq = ["net"] * half_net + ["gap"] + ["it"] * P["it_racks_per_row"] + ["gap"] + ["net"] * half_net
        n_it = n_net = 0
        for kind in seq:
            xc = x + RW / 2
            if kind == "it":
                n_it += 1
                rack(xc, zc, f, "%s, NVL72 rack %d" % (tag, n_it), hero=(k == 0 and rn == "A" and n_it == 4))
                for dz in BUS_DZ:
                    for dx in (-0.14, 0.14):
                        t.box("tapoff", xc + dx, 2.70, zc + f * dz, 0.20, 0.13, 0.13, group=tag)
                t.pipe("tcs_s", (xc - RW / 2 + 0.09, RH - 0.30, rear + f * 0.08), (xc - RW / 2 + 0.09, 2.50, rear + f * 0.08), 0.045, group=tag)
                t.pipe("tcs_r", (xc + RW / 2 - 0.09, RH - 0.30, rear + f * 0.22), (xc + RW / 2 - 0.09, 2.50, rear + f * 0.22), 0.045, group=tag)
            elif kind == "net":
                n_net += 1
                t.box0("netrack", x + 0.02, 0.07, zc - RD / 2 + 0.03, RW - 0.04, 2.19, RD - 0.06, group="%s, network rack %d" % (tag, n_net))
                for dz in (BUS_DZ[0], BUS_DZ[2]) if n_net % 2 else (BUS_DZ[1], BUS_DZ[3]):
                    t.box("tapoff", xc, 2.70, zc + f * dz, 0.20, 0.13, 0.13, group=tag)
            x += RW
        # row services carried by the pod frame: 4 busways, fibre raceway, TCS headers
        for j, dz in enumerate(BUS_DZ):
            zb = zc + f * dz
            t.box("busway", (ROW_X0 + ROW_X1) / 2, 2.86, zb, ROW_LEN, 0.14, 0.11, group=tag + ", busway %s" % "ABCD"[j])
            fx = FEED_X - j * 0.45
            yb = 4.0 + j * 0.22
            t.box0("feeder", ROW_X0 - 0.3, 2.86, zb - 0.055, 0.11, yb - 2.86 + 0.07, 0.11, group=tag + ", feeder %s" % "ABCD"[j])
            t.box0("feeder", fx, yb, zb - 0.055, ROW_X0 - 0.3 - fx + 0.11, 0.14, 0.11, group=tag + ", feeder %s" % "ABCD"[j])
        t.box("fibertray", (ROW_X0 + ROW_X1) / 2, 3.14, zc + f * 0.52, ROW_LEN, 0.05, 0.28, group=tag)
        t.pipe("tcs_s", (ROW_X0 + 2.6, 2.50, rear + f * 0.08), (main_x, 2.50, rear + f * 0.08), 0.15, group=tag)
        t.pipe("tcs_r", (ROW_X0 + 2.6, 2.50, rear + f * 0.22), (main_x + 0.2, 2.50, rear + f * 0.22), 0.15, group=tag)
        t.pipe("tcs_s", (main_x, 2.50, rear + f * 0.08), (main_x, TCS_S_Y, rear + f * 0.08), 0.15, group=tag)
        t.pipe("tcs_r", (main_x + 0.2, 2.50, rear + f * 0.22), (main_x + 0.2, TCS_R_Y, rear + f * 0.22), 0.15, group=tag)
        row_index += 1
    # pod TCS mains: link the two row risers, then run east over the fan wall to this pod's CDUs
    hz0, hz1 = z0 + RD, z0 + RD + P["hot_aisle"]
    pod_zc = (hz0 + hz1) / 2
    gm = "Pod %d TCS main" % (k + 1)
    sx_, rx_ = HX1 + 1.0, HX1 + 1.4                                          # supply and return headers above the CDUs
    t.pipe("tcs_s", (main_x, TCS_S_Y, hz0 - 0.08), (main_x, TCS_S_Y, hz1 + 0.08), 0.20, group=gm)
    t.pipe("tcs_r", (main_x + 0.2, TCS_R_Y, hz0 - 0.22), (main_x + 0.2, TCS_R_Y, hz1 + 0.22), 0.20, group=gm)
    t.pipe("tcs_s", (main_x, TCS_S_Y, pod_zc - 0.2), (sx_, TCS_S_Y, pod_zc - 0.2), 0.24, group=gm)
    t.pipe("tcs_r", (main_x + 0.2, TCS_R_Y, pod_zc + 0.2), (rx_, TCS_R_Y, pod_zc + 0.2), 0.24, group=gm)
    # ducted hot aisle: end doors and chimney walls up to the ceiling plenum
    g = "Pod %d hot aisle" % (k + 1)
    for xx in (ROW_X0 - 0.05, ROW_X1):
        t.box0("contain", xx, 0.07, hz0, 0.05, 4.9, P["hot_aisle"], group=g)
    for zz in (hz0, hz1 - 0.04):
        t.box0("contain", ROW_X0, RH + 1.0, zz, ROW_LEN, 4.97 - RH - 1.0, 0.04, group=g)
    # this pod's three CDUs, in line with the pod, in the gallery behind the east fan walls
    cz0 = pod_zc - 2.05
    for i in range(P["cdus_per_pod"]):
        cz = cz0 + i * 1.45
        g = "CDU gallery, pod %d, CDU %d" % (k + 1, i + 1)
        t.box0("cdu", HX1 + 0.7, 0.07, cz, 1.5, 2.2, 1.2, group=g)
        t.pipe("tcs_s", (sx_, 2.27, cz + 0.6), (sx_, TCS_S_Y, cz + 0.6), 0.16, group=g)
        t.pipe("tcs_r", (rx_, 2.27, cz + 0.6), (rx_, TCS_R_Y, cz + 0.6), 0.16, group=g)
        t.pipe("ht_s", (HX1 + 1.9, 2.27, cz + 0.3), (HX1 + 1.9, 4.30, cz + 0.3), 0.16, group=g)
        t.pipe("ht_r", (HX1 + 1.9, 2.27, cz + 0.9), (HX1 + 1.9, 4.65, cz + 0.9), 0.16, group=g)
        t.pipe("ht_s", (HX1 + 1.9, 4.30, cz + 0.3), (HX1 + 3.0, 4.30, cz + 0.3), 0.16, group=g)
        t.pipe("ht_r", (HX1 + 1.9, 4.65, cz + 0.9), (HX1 + 3.4, 4.65, cz + 0.9), 0.16, group=g)
    t.pipe("tcs_s", (sx_, TCS_S_Y, cz0 + 0.6), (sx_, TCS_S_Y, cz0 + 3.5), 0.24, group=gm)
    t.pipe("tcs_r", (rx_, TCS_R_Y, cz0 + 0.6), (rx_, TCS_R_Y, cz0 + 3.5), 0.24, group=gm)
# busway feeder trunks along the west side of the hall, one per power train
for j in range(4):
    fx = FEED_X - j * 0.45
    t.box0("feeder", fx, 4.0 + j * 0.22, HZ0, 0.14, 0.14, HZ1 - HZ0, group="Feeder trunk %s" % "ABCD"[j])
# lighting over the cold aisles
for k in range(P["pods"] + 1):
    zc = HZ0 + P["cold_aisle"] / 2 + k * (POD_W + P["cold_aisle"])
    t.box("light", (HX0 + HX1) / 2, 4.6, zc, 20.0, 0.05, 0.12)
# fibre spines from both row ends down to the two meet-me rooms
for fx in (ROW_X0 + 1.2, ROW_X1 - 1.2):
    t.box0("fibertray", fx - 0.15, 3.30, 4.0, 0.30, 0.05, HZ1 - 5.0)
# fan walls: three on the west wall, three on the east wall
fw = (HZ1 - HZ0 - 0.8) / 3
for side, xw in enumerate((HX0 + 0.1, HX1 - 1.4)):
    for i in range(P["fan_walls"] // 2):
        t.box0("fanwall", xw, 0.07, HZ0 + 0.4 + i * fw + 0.15, 1.3, 3.5, fw - 0.3, group="Fan wall %s%d" % ("WE"[side], i + 1))
# low-temperature loop to the fan walls
for xw in (HX0 + 0.75, HX1 - 0.75):
    t.pipe("lt_s", (xw - 0.15, 3.80, HZ0 + 1.0), (xw - 0.15, 3.80, HZ1 - 0.5), 0.18)
    t.pipe("lt_r", (xw + 0.15, 4.00, HZ0 + 1.0), (xw + 0.15, 4.00, HZ1 - 0.8), 0.18)
t.pipe("lt_s", (HX0 + 0.6, 3.80, HZ1 - 0.5), (66.5, 3.80, HZ1 - 0.5), 0.22)
t.pipe("lt_r", (HX0 + 0.9, 4.00, HZ1 - 0.8), (67.1, 4.00, HZ1 - 0.8), 0.22)
# high-temperature loop header along the CDU gallery, then out to the yard
t.pipe("ht_s", (HX1 + 3.0, 4.30, HZ0 + 1.0), (HX1 + 3.0, 4.30, HZ1 + 3.0), 0.36)
t.pipe("ht_r", (HX1 + 3.4, 4.65, HZ0 + 1.0), (HX1 + 3.4, 4.65, HZ1 + 3.4), 0.36)
t.pipe("ht_s", (HX1 + 3.0, 4.30, HZ1 + 3.0), (68.0, 4.30, HZ1 + 3.0), 0.36)
t.pipe("ht_r", (HX1 + 3.4, 4.65, HZ1 + 3.4), (68.6, 4.65, HZ1 + 3.4), 0.36)

# ---------------------------------------------------------------- IT power trains (west): rooms and yard
ROOM_Z0, ROOM_PITCH = 8.2, 9.5
for i in range(P["it_trains"]):
    zr = ROOM_Z0 + i * ROOM_PITCH
    name = "IT power train %s" % "ABCD"[i]
    if i:
        t.box0("partition", 2.0, 0, zr - 0.1, 16.0, 5.2, 0.1)
    for s in range(8):
        t.box0("swbd", 3.0 + s * 0.95, 0.07, zr + 0.5, 0.9, 2.3, 1.4, group=name)
    t.box0("ats", 11.2, 0.07, zr + 0.5, 1.6, 2.3, 1.4, group=name)
    for u_i in range(P["ups_per_train"]):
        x = 3.0 + u_i * 4.6
        t.box0("ups", x, 0.07, zr + 3.6, 2.0, 2.0, 1.0, group=name)
        for b in range(4):
            t.box0("battery", x + b * 0.65, 0.07, zr + 5.6, 0.6, 2.0, 0.9, group=name)
    for s in range(6):
        t.box0("dist", 4.0 + s * 0.95, 0.07, zr + 7.6, 0.9, 2.3, 1.2, group=name)
    # feeder from the distribution section to this train's trunk
    fx = FEED_X - i * 0.45
    t.box0("feeder", 9.6, 4.0 + i * 0.22, zr + 8.1, fx - 9.6 + 0.14, 0.14, 0.14, group=name)
    t.box0("feeder", 9.6, 2.37, zr + 8.1, 0.14, 1.77 + i * 0.22, 0.14, group=name)
    if not (HZ0 <= zr + 8.1 <= HZ1):
        z_a, z_b = sorted((zr + 8.1, HZ0 if zr + 8.1 < HZ0 else HZ1))
        t.box0("feeder", fx, 4.0 + i * 0.22, z_a, 0.14, 0.14, z_b - z_a + 0.14, group=name)
    # yard: transformer, ring-main unit, generator on its fuel tank
    zy = zr + 2.6
    t.box0("pad", -6.2, 0.0, zy - 0.4, 4.4, 0.15, 3.4)
    t.box0("xfmr", -5.6, 0.15, zy, 2.8, 2.5, 2.5, group=name)
    t.box0("rmu", -9.0, 0.0, zy + 0.6, 1.6, 1.9, 1.1, group=name)
    t.box0("duct", -5.0, 0.0, zy + 1.0, 5.2, 0.05, 0.4)
    t.box0("pad", -26.6, 0.0, zy - 0.6, 15.0, 0.15, 4.4)
    t.box0("gentank", -26.0, 0.15, zy - 0.2, 13.7, 0.9, 3.2, group=name)
    t.box0("gen", -26.0, 1.05, zy - 0.2, 13.7, 3.5, 3.2, group=name)
    t.cyl("stack", -14.4, 5.5, zy + 1.4, 0.6, 1.9, group=name)
    t.box0("duct", -12.3, 0.0, zy + 1.0, 3.4, 0.05, 0.4)
t.box0("mvgear", -24.0, 0.0, -1.5, 12.0, 3.4, 4.2, group="Utility MV intake")
t.box0("duct", -10.4, 0.0, 0.5, 0.5, 0.05, 43.0)
t.box0("duct", -12.0, 0.0, 0.5, 2.0, 0.05, 0.5)

# ---------------------------------------------------------------- mechanical power trains (east rooms, north yard)
for i in range(P["mech_trains"]):
    zr = 17.4 + i * 10.0
    name = "Mechanical power train %s" % "AB"[i]
    if i:
        t.box0("partition", 50.0, 0, zr - 0.2, 12.5, 5.2, 0.1)
    for s in range(5):
        t.box0("mswbd", 51.0 + s * 0.95, 0.07, zr + 0.6, 0.9, 2.3, 1.3, group=name)
    t.box0("mechups", 51.0, 0.07, zr + 4.0, 1.4, 2.0, 0.9, group=name)
    for b in range(2):
        t.box0("battery", 52.8 + b * 0.65, 0.07, zr + 4.0, 0.6, 2.0, 0.9, group=name)
    for s in range(4):
        t.box0("dist", 57.0 + s * 0.95, 0.07, zr + 4.0, 0.9, 2.3, 1.0, group=name + " (pump and chiller MCC)")
    zy = 58.0 + i * 6.0
    t.box0("pad", 29.4, 0.0, zy - 0.5, 13.6, 0.15, 4.0)
    t.box0("gentank", 30.0, 0.15, zy, 12.2, 0.9, 3.0, group=name)
    t.box0("mgen", 30.0, 1.05, zy, 12.2, 3.2, 3.0, group=name)
    t.cyl("stack", 40.6, 5.1, zy + 1.5, 0.5, 1.7, group=name)
    t.box0("pad", 46.4, 0.0, zy - 0.2, 4.0, 0.15, 3.2)
    t.box0("mxfmr", 47.0, 0.15, zy, 2.6, 2.4, 2.4, group=name)
    t.box0("rmu", 52.0, 0.0, zy + 0.6, 1.6, 1.9, 1.1, group=name)
    t.box0("duct", 49.6, 0.0, zy + 1.0, 2.4, 0.05, 0.4)
t.box0("duct", 54.0, 0.0, 54.0, 0.4, 0.05, 11.0)

# ---------------------------------------------------------------- pump room (east) and cooling yard
for i in range(4):
    z = 39.5 + i * 2.6
    t.box0("pump", 52.0, 0.07, z, 1.8, 1.0, 0.9, group="Pump room, HT loop pump %d" % (i + 1))
    t.cyl("pump", 54.3, 0.60, z + 0.45, 0.7, 0.8, "x", group="Pump room, HT loop pump %d" % (i + 1))
for i in range(3):
    z = 39.5 + i * 2.6
    t.box0("pump", 58.0, 0.07, z, 1.5, 0.9, 0.8, group="Pump room, LT loop pump %d" % (i + 1))
    t.cyl("pump", 60.0, 0.55, z + 0.4, 0.6, 0.7, "x", group="Pump room, LT loop pump %d" % (i + 1))
t.box0("skid", 58.0, 0.07, 47.8, 3.0, 1.8, 1.6, group="Pump room")
YX = 68.0
t.pipe("ht_s", (YX, 4.30, 2.0), (YX, 4.30, HZ1 + 3.0), 0.36)
t.pipe("ht_r", (YX + 0.6, 4.65, 2.0), (YX + 0.6, 4.65, HZ1 + 3.4), 0.36)
t.pipe("lt_s", (66.5, 3.80, 1.0), (66.5, 3.80, HZ1 - 0.5), 0.22)
t.pipe("lt_r", (67.1, 4.00, 0.4), (67.1, 4.00, HZ1 - 0.8), 0.22)
t.pipe("lt_s", (66.5, 3.80, 1.0), (86.0, 3.80, 1.0), 0.22)
t.pipe("lt_r", (67.1, 4.00, 0.4), (86.6, 4.00, 0.4), 0.22)
t.pipe("lt_s", (86.0, 3.80, 1.0), (86.0, 3.80, 16.0), 0.22)
t.pipe("lt_r", (86.6, 4.00, 0.4), (86.6, 4.00, 16.6), 0.22)
for i in range(P["ht_chillers"]):
    z = 3.0 + i * 5.4
    name = "HT chiller %d" % (i + 1)
    t.box0("pad", 70.5, 0.0, z - 0.3, 13.0, 0.15, 3.0)
    t.box0("htchiller", 71.0, 0.15, z, 12.0, 2.5, 2.4, group=name)
    for j in range(9):
        for jj in range(2):
            t.cyl("fan", 71.8 + j * 1.3, 2.75, z + 0.6 + jj * 1.2, 1.0, 0.2, group=name)
    t.pipe("ht_s", (YX, 4.30, z + 0.8), (71.0, 4.30, z + 0.8), 0.20, group=name)
    t.pipe("ht_r", (YX + 0.6, 4.65, z + 1.6), (71.0, 4.65, z + 1.6), 0.20, group=name)
for i in range(P["lt_chillers"]):
    z = 3.0 + i * 5.4
    name = "LT chiller %d" % (i + 1)
    t.box0("pad", 88.5, 0.0, z - 0.3, 10.0, 0.15, 3.0)
    t.box0("ltchiller", 89.0, 0.15, z, 9.0, 2.5, 2.4, group=name)
    for j in range(7):
        for jj in range(2):
            t.cyl("fan", 89.7 + j * 1.25, 2.75, z + 0.6 + jj * 1.2, 1.0, 0.2, group=name)
    t.pipe("lt_s", (86.0, 3.80, z + 0.8), (89.0, 3.80, z + 0.8), 0.16, group=name)
    t.pipe("lt_r", (86.6, 4.00, z + 1.6), (89.0, 4.00, z + 1.6), 0.16, group=name)
for i in range(P["storage_tanks"]):
    name = "Thermal storage tank, %s loop" % ("HT", "LT")[i % 2]
    t.box0("pad", 89.5 + i * 5.0, 0.0, 22.5, 4.0, 0.15, 4.0)
    t.cyl("tank", 91.5 + i * 5.0, 2.15, 24.5, 3.0, 4.0, group=name)

# ---------------------------------------------------------------- cameras
hx, hy, hz, hf = HERO
z_hot = HZ0 + P["cold_aisle"] + RD + P["hot_aisle"] / 2
t.camera("site", (132, 78, -62), (22, 0, 26), "Whole site")
t.camera("building", (32, 76, -30), (32, 0, 27), "Building cutaway")
t.camera("cooling-yard", (112, 24, -12), (80, 2, 16), "Cooling yard")
t.camera("power-yard", (-50, 26, -10), (-10, 1, 26), "Power yard")
t.camera("hall", (49, 12.5, 9.5), (32, 1.0, 27), "Data hall")
t.camera("cold-aisle", (ROW_X0 - 3.6, 1.9, HZ0 + 0.75), (ROW_X0 + 6, 1.3, HZ0 + 1.7), "Cold aisle")
t.camera("hot-aisle", (ROW_X0 - 1.2, 2.1, z_hot), (ROW_X0 + 6, 1.5, z_hot), "Hot aisle and piping")
t.camera("rack", (hx - 2.3, 2.05, hz - 1.15), (hx + 0.2, 1.25, hz + 0.6), "One NVL72 rack")
t.camera("tray", (hx - 0.45, hy + 0.62, hz - 0.75), (hx, hy - 0.02, hz + 0.02), "Compute tray")
t.camera("cdu-gallery", (GX1 + 9.0, 9.0, HZ1 + 7.0), (HX1 + 1.5, 1.8, (HZ0 + HZ1) / 2 + 2.0), "CDU gallery")
t.camera("electrical", (-3, 15, 1), (11, 1, 24), "Electrical rooms")
t.camera("plan", (30, 150, 26.5), (30, 0, 27), "Plan view")

# ---------------------------------------------------------------- attach BOM data and export
bom_path = os.path.join(ROOT, "data", "bom.json")
if os.path.exists(bom_path):
    items = {i["id"]: i for i in json.load(open(bom_path))["items"]}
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

power_path = os.path.join(ROOT, "data", "loadflow-gb300-nvl72-hall.json")          # results of tools/loadflow.py, shown in the viewer
if os.path.exists(power_path):
    t.meta["power"] = json.load(open(power_path))

stats = t.write_all(os.path.join(HERE, "out"))
c = t.counts()
print("wrote twin:", stats, "| NVL72 racks:", c["frame"] // 6, "| net racks:", c["netrack"], "| compute trays:", c["compute"] + 1,
      "| CDUs:", c["cdu"], "| UPS:", c["ups"], "| IT kW: %d" % IT_KW, "| hall m2: %.0f" % ((HX1 - HX0) * (HZ1 - HZ0)))
