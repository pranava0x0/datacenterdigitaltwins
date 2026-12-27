"""Screening studies of a twin's power trains: load flow, bolted-fault level, and utility-loss ride-through.

Reads the twin's power arrangement from twins/<id>/power.json:
  racks      [{n, kw, peak_kw?}]        rack groups; peak_kw is the electrical design point, if known
  trains     [{name, mva, carries, group}]  carries is a list of "it" and/or "mech": which loads the train shares
  ups_kw_per_train, ups_runtime_min, swbd_ka, lv_kv, tank_m3, loop_dt_k, assumptions, fault_vk_cases
  storage_design (optional)  separate facility tanks, in addition to the legacy pooled estimate
  operating_states (optional)  how many of the first rack group run in each case, where the design curtails
             racks instead of carrying the full hall on N trains: {normal, normal_peak, train_out, train_out_peak,
             source}. Without it every rack runs in every case. With it, an extra case shows one IT train out with
             no curtailment, so the reason for the design's limit is visible.
Every input not stated by the reference design sits under "assumptions" and is listed in the output.

1. Load flow (pandapower): normal running, loss of each train in turn, and the rack power peak with and
   without one IT train out. Reports transformer loading, LV bus voltage and losses.
2. Fault level (pandapower, IEC 60909): three-phase bolted fault on each LV main bus, against the switchboard rating.
3. Ride-through (energy balance, no solver): what the UPS batteries and any thermal storage must cover between
   losing the utility and having generators and chillers back.

Balanced steady-state screening only. Not modelled: UPS control behaviour, static transfer, protection settings,
harmonics, motor fault contribution, the 50 VDC rack distribution.

Run:  .venv/bin/python tools/loadflow.py [twin-id]      writes data/loadflow-<twin-id>.json
"""
import json
import math
import os
import sys
import warnings

import pandapower as pp
import pandapower.shortcircuit as sc
from thermal_storage import WATER_CP_KJ_PER_KG_K, isolated_storage

warnings.simplefilter("ignore", FutureWarning)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TWIN = sys.argv[1] if len(sys.argv) > 1 else "gb300-nvl72-hall"
CFG = json.load(open(os.path.join(ROOT, "twins", TWIN, "power.json")))

RACKS, TRAINS, A = CFG["racks"], CFG["trains"], CFG["assumptions"]
LV_KV, UPS_KW, UPS_MIN, SWBD_KA = CFG["lv_kv"], CFG["ups_kw_per_train"], CFG["ups_runtime_min"], CFG["swbd_ka"]
TANK_M3, LOOP_DT_K = CFG.get("tank_m3", 0.0), CFG.get("loop_dt_k", 0.0)
IT_TRAINS = [t["name"] for t in TRAINS if "it" in t["carries"]]
MECH_TRAINS = [t["name"] for t in TRAINS if "mech" in t["carries"]]
MECH_ONLY = [n for n in MECH_TRAINS if n not in IT_TRAINS]
NOMINAL_KW = RACKS[0]["kw"]
PEAK_KW = RACKS[0].get("peak_kw")
STATES = CFG.get("operating_states") or {}


def active(out=None, peak=False, curtail=True):
    """Racks of the first group running: the design's operating state for this case, or all of them."""
    if not curtail:
        return RACKS[0]["n"]
    key = ("train_out" if out in IT_TRAINS else "normal") + ("_peak" if peak else "")
    return STATES.get(key, RACKS[0]["n"])


def it_kw(peak=False, n_ai=None):
    n_ai = RACKS[0]["n"] if n_ai is None else n_ai
    return sum((n_ai if i == 0 else r["n"]) * (r.get("peak_kw", r["kw"]) if peak else r["kw"]) for i, r in enumerate(RACKS))


def build(out=None, peak=False, it_vk=None, n_ai=None):
    net = pp.create_empty_network(sn_mva=10)
    mv = pp.create_bus(net, vn_kv=A["mv_kv"], name="MV intake")
    pp.create_ext_grid(net, mv, vm_pu=1.0, name="Utility", s_sc_max_mva=A["grid_fault_mva"], rx_max=A["grid_rx"])
    live_it = [n for n in IT_TRAINS if n != out]
    live_me = [n for n in MECH_TRAINS if n != out]
    for t in TRAINS:
        if t["name"] == out:
            continue
        vk = A["transformer_vk_percent"][str(t["mva"])]
        if it_vk and "it" in t["carries"]:
            vk = it_vk
        lv = pp.create_bus(net, vn_kv=LV_KV, name=t["name"] + " LV")
        pp.create_transformer_from_parameters(net, mv, lv, sn_mva=t["mva"], vn_hv_kv=A["mv_kv"], vn_lv_kv=LV_KV, vk_percent=vk,
                                              vkr_percent=A["transformer_vkr_percent"], pfe_kw=t["mva"] * 1.1, i0_percent=0.3, name=t["name"])
        p = q = 0.0
        if "it" in t["carries"]:
            kw = it_kw(peak, n_ai) / A["ups_efficiency"] / len(live_it)
            p, q = p + kw, q + kw * math.tan(math.acos(A["it_power_factor"]))
        if "mech" in t["carries"]:
            kw = A["mech_peak_kw"] / len(live_me)
            p, q = p + kw, q + kw * math.tan(math.acos(A["mech_power_factor"]))
        pp.create_load(net, lv, p_mw=p / 1000, q_mvar=q / 1000, name=t["name"])
    return net


def load_flow(label, out=None, peak=False, ride=None, curtail=True, note=None):
    n_ai = active(out, peak, curtail)
    net = build(out, peak, n_ai=n_ai)
    pp.runpp(net, numba=False)
    rows = []
    for i, t in net.trafo.iterrows():
        r = net.res_trafo.loc[i]
        rows.append(dict(train=t["name"], rating_mva=float(t["sn_mva"]), load_kw=round(float(r["p_lv_mw"]) * -1000),
                         loading_pct=round(float(r["loading_percent"]), 1),
                         lv_voltage_pu=round(float(net.res_bus.vm_pu[t["lv_bus"]]), 4), loss_kw=round(float(r["pl_mw"]) * 1000, 1)))
    live_it = sum(1 for n in IT_TRAINS if n != out)
    per = it_kw(peak, n_ai) / live_it
    extra = dict(active_racks=n_ai, racks=RACKS[0]["n"], it_kw=round(it_kw(peak, n_ai))) if STATES else {}
    if note:
        extra["note"] = note
    elif STATES and n_ai < RACKS[0]["n"]:
        extra["note"] = "%d of %d AI racks running, as the design states for this case. %s" % (n_ai, RACKS[0]["n"], STATES.get("source", ""))
    return dict(case=label, out=out, rack_kw=PEAK_KW if peak else NOMINAL_KW, trains=rows, **extra, grid_mw=round(float(net.res_ext_grid.p_mw.sum()), 3),
                loss_kw=round(float(net.res_trafo.pl_mw.sum()) * 1000, 1), ups_kw_per_train=UPS_KW,
                ups_output_kw_per_train=round(per), ups_loading_pct=round(100 * per / UPS_KW, 1), ride=ride)


def fault_level(it_vk):
    net = build(it_vk=it_vk)
    sc.calc_sc(net, case="max", ip=True)
    ka = {t["name"]: round(float(net.res_bus_sc.ikss_ka[t["lv_bus"]]), 1) for _, t in net.trafo.iterrows()}
    it_ka = ka[IT_TRAINS[0]]
    return dict(it_transformer_vk_percent=it_vk, it_bus_ka=it_ka, mech_bus_ka=ka[MECH_ONLY[0]] if MECH_ONLY else None,
                rating_ka=SWBD_KA, it_within_rating=it_ka <= SWBD_KA)


def ride_through(label, live, peak):
    n_ai = active(IT_TRAINS[0] if live < len(IT_TRAINS) else None, peak)
    load = it_kw(peak, n_ai)
    per = load / live
    battery_kwh = UPS_KW * UPS_MIN / 60                                        # per train, at the UPS output
    used = per * A["generator_on_load_s"] / 3600
    no_chiller_s = A["generator_on_load_s"] + A["chiller_restart_s"]
    tank_kwh = TANK_M3 * 1000 * WATER_CP_KJ_PER_KG_K * LOOP_DT_K / 3600 if TANK_M3 and LOOP_DT_K else None
    ride = dict(case=label, ups_output_kw_per_train=round(per), battery_kwh_per_train=round(battery_kwh),
                battery_runtime_min=round(battery_kwh / per * 60, 1), battery_used_pct=round(100 * used / battery_kwh, 1),
                tank_kwh_thermal=round(tank_kwh) if tank_kwh else None,
                tank_runtime_min=round(tank_kwh / load * 60, 1) if tank_kwh else None,
                time_without_chillers_min=round(no_chiller_s / 60, 1),
                tank_margin_min=round(tank_kwh / load * 60 - no_chiller_s / 60, 1) if tank_kwh else None)
    if CFG.get("storage_design") is not None:
        support_kw = it_kw(peak, n_ai=0)
        ride["isolated_storage"] = isolated_storage(CFG["storage_design"], load - support_kw, support_kw)
    return ride


n_it = len(IT_TRAINS)
rides = [ride_through("Normal", n_it, False), ride_through("One IT train out", n_it - 1, False)]
if PEAK_KW:
    rides.append(ride_through("One IT train out at rack power peak", n_it - 1, True))

cases = [load_flow("Normal", ride=0)] + [load_flow(t["name"] + " out", t["name"], ride=1 if t["name"] in IT_TRAINS else 0) for t in TRAINS]
if PEAK_KW:
    cases += [load_flow("Rack power peak (%g kW)" % PEAK_KW, None, True, ride=None),
              load_flow("Rack power peak, %s out" % IT_TRAINS[0], IT_TRAINS[0], True, ride=2)]
if STATES.get("train_out", RACKS[0]["n"]) < RACKS[0]["n"]:
    cases.append(load_flow("%s out, no racks curtailed (not the design)" % IT_TRAINS[0], IT_TRAINS[0], ride=None, curtail=False,
                           note="All %d AI racks kept running with one IT train out: the UPS go over rating, which is why the "
                                "design curtails racks in this case." % RACKS[0]["n"]))
for c in cases:
    worst = max(c["trains"], key=lambda r: r["loading_pct"])
    print("%-26s grid %5.2f MW | losses %5.1f kW | worst %s %5.1f%% | min LV %.3f pu | UPS %5.1f%%" % (
        c["case"], c["grid_mw"], c["loss_kw"], worst["train"], worst["loading_pct"],
        min(r["lv_voltage_pu"] for r in c["trains"]), c["ups_loading_pct"]))

faults = [fault_level(v) for v in CFG["fault_vk_cases"]]
for f in faults:
    print("fault, IT transformers at %g%%: IT bus %.1f kA, mechanical bus %s kA, rating %.0f kA" % (
        f["it_transformer_vk_percent"], f["it_bus_ka"], f["mech_bus_ka"], f["rating_ka"]))
for r in rides:
    print("ride-through, %-36s battery %4.1f min (%4.1f%% used by generator pickup) | tank %s min vs %.1f min without chillers" % (
        r["case"], r["battery_runtime_min"], r["battery_used_pct"], r["tank_runtime_min"], r["time_without_chillers_min"]))
    if "isolated_storage" in r:
        storage = r["isolated_storage"]
        print("  Separate facility tanks at IT load (nominal water, minutes): "
              f"HT {storage['ht']['runtime_min']}, LT {storage['lt']['runtime_min']}")

vk_txt = ", ".join("%g%% (%g MVA)" % (v, float(k)) for k, v in A["transformer_vk_percent"].items())
out = dict(
    twin=TWIN, basis=CFG["basis"], confirmed=CFG.get("confirmed", ""),
    tool="pandapower " + pp.__version__, assumptions=A, cases=cases, fault=faults, ride_through=rides,
    groups={t["name"]: t["group"] for t in TRAINS},
    assumptions_text="%g kV supply, %g MVA grid fault level, transformer impedance %s, %g MW mechanical peak, %d%% UPS efficiency, "
                     "generators on load in %g s, chillers back %g s later." % (
                         A["mv_kv"], A["grid_fault_mva"], vk_txt, A["mech_peak_kw"] / 1000, round(A["ups_efficiency"] * 100),
                         A["generator_on_load_s"], A["chiller_restart_s"]) + (" " + A["notes"] if A.get("notes") else ""),
    timeline=[
        dict(t_s=0, event="Utility lost. UPS batteries carry the IT load. Chillers stop."),
        dict(t_s=A["generator_on_load_s"], event="Generators on load (assumed). UPS batteries stop discharging."),
        dict(t_s=A["generator_on_load_s"] + A["chiller_restart_s"], event="Chillers back at capacity (assumed)."),
        dict(t_s=UPS_MIN * 60, event="Rated limit of the UPS batteries (%g minutes)." % UPS_MIN),
    ],
    note="Screening study. Inputs under 'assumptions' are not from the reference design. Battery runtime is on an energy basis from "
         "%g minutes at %s kW per train." % (UPS_MIN, format(int(UPS_KW), ",")) + (
             " Tank runtime uses the full %g m3 over a %g K loop temperature difference against the whole IT load." % (TANK_M3, LOOP_DT_K) if TANK_M3 else
             " No thermal storage is described for this design."),
)
if CFG.get("storage_design") is not None:
    out["storage_design"] = CFG["storage_design"]
path = os.path.join(ROOT, "data", "loadflow-%s.json" % TWIN)
json.dump(out, open(path, "w"), indent=1)
print("wrote", os.path.relpath(path, ROOT))
