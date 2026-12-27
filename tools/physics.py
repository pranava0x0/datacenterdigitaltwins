#!/usr/bin/env python3
"""Single-source cooling, energy, water, and 3D POD thermal surrogate builder.

Generates:
  - data/thermal-models.js        (window.THERMAL_MODELS = ...)
      Generalized cooling, PUE, on-site vs. upstream grid water models for all
      All published twins, plus the deterministic 6-stop "Follow the Heat" state
      table for gb300-nvl72-hall.
  - data/pod-gb300-nvl72-hall.js  (window.POD_THERMAL = ...)
      Real 3D finite-volume steady-state advection-diffusion solver over the
      gb300-nvl72-hall data hall (24 x 10 x 16 voxels), swept across 60
      operating points (util x ts x ta), compressed via SVD/POD to mean + top
      K=6 int8-quantized spatial modes + trilinear weight table (< 80 KB).

Run:
  .venv/bin/python tools/physics.py
"""
from __future__ import annotations

import base64
import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

CP_WATER_KJ_KGK = 4.184          # kJ / (kg * K)
RHO_WATER_KG_L = 1.0             # kg / L
CP_AIR_KJ_KGK = 1.005            # kJ / (kg * K)
RHO_AIR_KG_M3 = 1.18             # kg / m^3 at ~25 C

# US thermal grid average consumptive water intensity (L/kWh)
WUE_GRID_DEFAULT = {
    "value": 1.8,
    "range": [1.1, 2.5],
    "unit": "L/kWh",
    "basis": "estimate",
    "source": "US thermal power-plant average (~1.8 L/kWh, HARC / NREL / LBNL literature range; hydro/wind/solar near 0, steam/nuclear/coal higher).",
}

# Cooling topology defaults (on-site WUE L/kWh, design PUE estimate)
TOPOLOGY_SPECS = {
    "dlc-chiller": {
        "label": "Direct-to-chip liquid + air-cooled free-cooling chillers",
        "wue_onsite_l_per_kwh": 0.0,
        "wue_onsite_range": [0.0, 0.05],
        "pue_default": 1.09,
        "liquid_frac": 0.87,
        "note": "Closed-loop air-cooled free-cooling chillers use near-zero operational cooling water (makeup/glycol maintenance only, estimate).",
    },
    "dlc-dry-cooler": {
        "label": "Direct-to-chip liquid + adiabatic/dry coolers",
        "wue_onsite_l_per_kwh": 0.27,
        "wue_onsite_range": [0.0, 0.50],
        "pue_default": 1.12,
        "liquid_frac": 0.85,
        "note": "Adiabatic dry coolers run dry most of the year and consume water on hot days (~0.27 L/kWh Microsoft 2025 low-water fleet benchmark, estimate).",
    },
    "air-chiller": {
        "label": "Air-cooled chillers / closed-loop dry rejection",
        "wue_onsite_l_per_kwh": 0.02,
        "wue_onsite_range": [0.0, 0.08],
        "pue_default": 1.32,
        "liquid_frac": 0.0,
        "note": "Air-cooled chillers reject heat directly to ambient air with negligible on-site evaporation (closed-loop makeup only, estimate).",
    },
    "evap-tower": {
        "label": "Evaporative / water-cooled chillers & cooling towers",
        "wue_onsite_l_per_kwh": 1.8,
        "wue_onsite_range": [1.2, 2.3],
        "pue_default": 1.25,
        "liquid_frac": 0.0,
        "note": "Evaporative heat rejection typical range 1.2-2.3 L/kWh (Microsoft legacy evaporative fleet 2.3 L/kWh; LBNL 2016 baseline 1.8 L/kWh, estimate).",
    },
    "hybrid": {
        "label": "Hybrid / air-economizer or adiabatic-assisted",
        "wue_onsite_l_per_kwh": 0.27,
        "wue_onsite_range": [0.10, 0.55],
        "pue_default": 1.18,
        "liquid_frac": 0.0,
        "note": "Mixed dry/adiabatic or outside-air economizer cooling; on-site water depends heavily on local climate (estimate).",
    },
}

# Curated site-level IT MW & cooling topology overrides grounded in catalog.json / site.json / design.py
TWIN_OVERRIDES: dict[str, dict[str, Any]] = {
    "gb300-nvl72-hall": {
        "it_mw": 7.536, "it_mw_basis": "confirmed",
        "it_mw_note": "48 NVL72 racks x 142 kW + 48 network racks x 15 kW (Schneider RD110).",
        "topology": "dlc-chiller", "topology_basis": "confirmed",
        "pue_design": 1.09, "liquid_frac": 0.87,
    },
    "vertiv-027": {
        "it_mw": 2.512, "it_mw_basis": "confirmed",
        "it_mw_note": "16 NVL72 racks x 142 kW + 24 support racks x 10 kW (Vertiv #027).",
        "topology": "dlc-chiller", "topology_basis": "confirmed",
        "pue_design": 1.12, "liquid_frac": 0.85,
    },
    "amd-helios-rd121": {
        "it_mw": 10.440, "it_mw_basis": "confirmed",
        "it_mw_note": "40 AMD Helios MI455X racks x 246 kW + 22 support racks (Schneider RD121).",
        "topology": "dlc-dry-cooler", "topology_basis": "confirmed",
        "pue_design": 1.12, "liquid_frac": 0.86,  # Legacy catalog fallback only.
    },
    "schneider-rd115-rapidscale": {
        "it_mw": 11.408, "it_mw_basis": "reported",
        "capacity_scope": "reported-design", "model_scope": "design-sensitivity",
        "it_mw_note": "RD115 all-active Max-Q design case: 56 AI racks x 188 kW plus 32 network racks x 27.5 kW = 11,408 kW IT, using all four IT trains including the redundant train (power.json). The separate 10,414 kW case is 42 AI racks at Max-P with one IT train down. This is a design sensitivity, not metered operation; PUE and annualized water remain screening assumptions.",
        "topology": "dlc-dry-cooler", "topology_basis": "confirmed",
        "pue_design": 1.10, "liquid_frac": 0.88,
        "pue_note": "The interactive PUE starts from a generic 1.10 screening approximation, not a vendor annualized PUE or peak-demand prediction. The vendor's separate annualized Max-Q climate cases do not drive these sliders or annual water estimates.",
        "annual_pue_design": {
            "scope": "annualized-maxq-reference-design",
            "basis": "reported-design", "validation": "not-validated",
            "unit": "kWh facility / kWh IT",
            "source": {
                "id": "schneider-rd115dsr0-rev0",
                "document_ref": "RD115DSR0", "revision": "RD115 Revision 0",
                "publisher_version": "1.2", "checked": "2026-12-25",
                "url": "https://download.se.com/files?p_Doc_Ref=RD115DSR0",
                "locator": "Page 1, Annualized PUE at Max-Q operating state",
                "local_archive": "research/raw/34e-rd115-datasheet-text.txt",
                "archive_sha256": "2d56117b58a3b19e955df68eccc76809b35c2453f4baec7f87593080305205e9",
            },
            "scenarios": [
                {"climate": "San Francisco, CA", "pue": 1.12},
                {"climate": "Dallas, TX", "pue": 1.13},
            ],
            "it_load_schedule": None, "weather_year": None,
            "annual_it_energy_kwh": None, "annual_facility_energy_kwh": None,
            "note": "Published annualized design ratios, not measured site PUE or instantaneous/peak demand. Annual energy is unknown: the source does not supply the IT load schedule or weather year. The current-load annual water extrapolation is a separate screening assumption.",
        },
    },
    "vertiv-megamod-hdx-combo": {
        "it_mw": 5.200, "it_mw_basis": "confirmed",
        "it_mw_note": "32 compute racks x 142 kW + 40 support racks x 16.4 kW (Vertiv MegaMod HDX Combo).",
        "topology": "dlc-chiller", "topology_basis": "confirmed",
        "pue_design": 1.12, "liquid_frac": 0.85,
    },
    "vertiv-onecore-12p5": {
        "it_mw": 12.494, "it_mw_basis": "confirmed",
        "it_mw_note": "80 GB200 NVL72 racks x 132 kW + 156 support racks x 12.4 kW (Vertiv OneCore 12.5).",
        "topology": "dlc-chiller", "topology_basis": "confirmed",
        "pue_design": 1.12, "liquid_frac": 0.85,
    },
    "vantage-va2": {
        "it_mw": 96.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated from 51 diesel backup generators and 78 roof cooling units counted on imagery (8 on-site gas turbines supply primary power, DEQ permit 74242).",
        "topology": "air-chiller", "topology_basis": "estimate",
        "grid_fraction": None,
        "wue_grid_note": "On-site simple-cycle gas turbines supply primary power (near-zero steam-cycle water use vs. US grid average 1.8 L/kWh).",
    },
    "great-oak-aws-manassas": {
        "it_mw": 120.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated from 93 x 2.5 MW Cat 3516C-HD generators (DEQ 74129 reported) and 424 roof exhaust fans across 4 halls.",
        "topology": "hybrid", "topology_basis": "estimate",
    },
    "cyrusone-chandler-az": {
        "it_mw": 169.0, "it_mw_basis": "reported",
        "it_mw_note": "169 MW campus across 6 buildings (CyrusOne reported; ~2M sq ft).",
        "topology": "air-chiller", "topology_basis": "reported",
    },
    "dataone-vineland": {
        "it_mw": 90.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated from 62 natural-gas generator sets (NJDEP enforcement order; G3516H reported). Roof cooling units are not modeled.",
        "topology": "air-chiller", "topology_basis": "estimate",
        "grid_fraction": None,
    },
    "marathon-granbury-tx": {
        "it_mw": 300.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated for two open fan-wall air-cooled crypto-mine structures next to Wolf Hollow gas plant (300 fan banks).",
        "topology": "hybrid", "topology_basis": "estimate",
        "wue_onsite_l_per_kwh": 0.0,
        "wue_onsite_range": [0.0, 0.05],
        "pue_design": 1.08,
    },
    "xai-southaven-colonial-hills": {
        "it_mw": 450.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated from 41 permitted gas turbines (MS DEQ PSD permit 0680-00119); site models the turbine plant only.",
        "topology": "air-chiller", "topology_basis": "estimate",
        "grid_fraction": None,
        "wue_grid_note": "Dedicated on-site gas turbines supply power (simple-cycle water consumption is lower than US grid steam-turbine average 1.8 L/kWh).",
    },
    "stargate-abilene-tx": {
        "it_mw": 1200.0, "it_mw_basis": "reported",
        "it_mw_note": "About 1.2 GW campus across 8 main buildings, 640 air-cooled chillers (Epoch AI estimate), 10 gas turbines and 62 diesel generators.",
        "topology": "air-chiller", "topology_basis": "reported",
        "grid_fraction": None,
    },
    "aws-new-carlisle-in": {
        "it_mw": 450.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated from 234 diesel generators (IDEM permit) and 33 ha of hall roof area (18 OSM buildings).",
        "topology": "hybrid", "topology_basis": "estimate",
    },
    "aws-salem-township-pa": {
        "it_mw": 180.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated from 109 permitted diesel generators adjacent to Susquehanna nuclear plant (25,138 m2 hall).",
        "topology": "hybrid", "topology_basis": "estimate",
        "wue_grid_note": "Co-located with Susquehanna nuclear plant (evaporative cooling towers consume more water per kWh than solar/wind).",
    },
    "cyrusone-aurora-il": {
        "it_mw": 80.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated from 3 buildings (61,000 m2), ~104 air-cooled chillers and 38 generators counted on imagery.",
        "topology": "air-chiller", "topology_basis": "reported",
    },
    "dowagiac-mi": {
        "it_mw": 30.0, "it_mw_basis": "reported",
        "it_mw_note": "About 30 MW former factory operated by Alliance Cloud Services (55,000 m2, reported).",
        "topology": "air-chiller", "topology_basis": "estimate",
    },
    "aws-wilmington-oh": {
        "it_mw": 400.0, "it_mw_basis": "estimate",
        "it_mw_note": "Estimated for 9 proposed AWS halls and ~244-250 diesel generators (reported in AWS noise study).",
        "topology": "hybrid", "topology_basis": "estimate",
    },
    "related-oracle-saline-mi": {
        "capacity_kind": "facility", "facility_capacity_mw": 1400.0,
        "capacity_basis": "reported",
        "capacity_note": "1.4 GW approved DTE special contract load (MPSC 2025-12-18; ENR ~1,383 MW). Closed-loop air-cooled, no evaporative cooling permitted (consent judgment 3(g)).",
        "topology": "air-chiller", "topology_basis": "confirmed",
        "wue_onsite_l_per_kwh": 0.0,
        "wue_onsite_range": [0.0, 0.02],
        "pue_design": 1.18,
    },
    "martin-santa-clara-ca": {
        "it_mw": 64.0, "it_mw_basis": "reported",
        "capacity_scope": "reported-design", "model_scope": "design-sensitivity",
        "it_mw_note": "Final EIR section 3.3.10 design sensitivity: 64 MW IT with assumed worst-day PUE 1.45 gives 92.8 MW building demand. The separate average-design case is about 80.7 MW at assumed PUE 1.26. Neither is current telemetry or metered consumption; 92.8 MW is not the separate 96.8 MW maximum facility-load boundary in Appendix A.",
        "topology": "air-chiller", "topology_basis": "reported",
        "pue_design": 1.45,
        "pue_note": "Final EIR section 3.3.10 worst-day design assumption. Annualized sensitivity holds this scenario fixed; it is not the reported average-design PUE 1.26 or an observed annual PUE.",
        "grid_fraction": 1.0,
        "electricity_supply_note": "Final EIR describes normal SVP electricity supply and backup generators that cannot export to the grid. The all-grid scenario represents normal supply; annual backup dispatch has not been measured.",
        "wue_onsite_note": "Cooling-only screening assumption of 0.02 L/kWh IT for air-cooled chillers, not a Martin water measurement. Excludes domestic water and water associated with electricity generation.",
    },
}


def load_scene_js(path: Path) -> dict[str, Any]:
    txt = path.read_text(encoding="utf-8")
    return json.loads(txt[txt.index("=") + 1 :].strip().rstrip(";"))


def interp_flow_table(flow_table: list[list[float]], supply_c: float) -> float:
    """Linearly interpolate rack coolant flow (L/min per rack) from OEM table."""
    pts = sorted(flow_table, key=lambda r: r[0])
    if supply_c <= pts[0][0]:
        return float(pts[0][1])
    if supply_c >= pts[-1][0]:
        return float(pts[-1][1])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= supply_c <= x1:
            t = (supply_c - x0) / (x1 - x0) if x1 != x0 else 0.0
            return float(y0 + t * (y1 - y0))
    return float(pts[-1][1])


def solve_cooling_state(model: dict[str, Any], util: float, ts: float, ta: float) -> dict[str, Any]:
    """Deterministic checked-numbers cooling state solver for liquid-cooled hall.

    Satisfies Q = m_dot * cp * dT identically on both the TCS (rack) and HT (facility) loops.
    """
    util = float(util)
    ts = float(ts)
    ta = float(ta)

    n_racks = int(model["compute_racks"])
    rack_kw_max = float(model["rack_kw_max"])
    liquid_frac = float(model["liquid_frac"])
    other_it_kw = float(model["other_it_kw"])
    cdu_approach_k = float(model["cdu_approach_k"])
    lt_supply_c = float(model["lt_supply_c"])
    free_approach_k = float(model["free_approach_k"])
    pump_overhead = float(model["pump_overhead"])
    free_fan_overhead = float(model["free_fan_overhead"])
    ht_chiller_cop = float(model["ht_chiller_cop"])
    lt_chiller_cop = float(model["lt_chiller_cop"])
    fanwall_overhead = float(model["fanwall_overhead"])
    elec_loss_frac = float(model["elec_loss_frac"])
    misc_frac = float(model["misc_frac"])

    q_compute_kw = n_racks * rack_kw_max * util
    q_net_kw = other_it_kw * (0.4 + 0.6 * util)
    p_it_kw = q_compute_kw + q_net_kw

    q_liquid_kw = q_compute_kw * liquid_frac
    q_air_kw = q_compute_kw * (1.0 - liquid_frac) + q_net_kw

    # Rack-level flow & temperature rise (Q = m_dot * cp * dT)
    flow_per_rack_lpm = interp_flow_table(model["flow_table"], ts)
    flow_tcs_lpm = n_racks * flow_per_rack_lpm
    m_dot_tcs_kgs = (flow_tcs_lpm / 60.0) * RHO_WATER_KG_L
    dt_tcs_k = q_liquid_kw / (m_dot_tcs_kgs * CP_WATER_KJ_KGK) if m_dot_tcs_kgs > 0 else 0.0
    t_tcs_return_c = ts + dt_tcs_k

    # GPU cold plate temperature (chip-to-water thermal resistance ~8-14 K scaled by util)
    t_coldplate_c = ts + 0.5 * dt_tcs_k + 10.0 * util

    # CDU heat exchanger -> Facility HT water loop
    t_ht_supply_c = ts - cdu_approach_k
    dt_ht_k = dt_tcs_k if dt_tcs_k > 1e-6 else 10.0
    t_ht_return_c = t_ht_supply_c + dt_ht_k
    m_dot_ht_kgs = q_liquid_kw / (CP_WATER_KJ_KGK * dt_ht_k) if dt_ht_k > 0 else 0.0
    flow_ht_lpm = (m_dot_ht_kgs / RHO_WATER_KG_L) * 60.0

    # Cooling yard HT chiller / free-cooling power
    ht_free = ta + free_approach_k <= t_ht_supply_c
    p_ht_reject_kw = q_liquid_kw * (free_fan_overhead if ht_free else (1.0 / ht_chiller_cop + free_fan_overhead))

    # LT loop & fan walls for residual air load
    lt_free = ta + free_approach_k <= lt_supply_c
    p_lt_reject_kw = q_air_kw * (free_fan_overhead if lt_free else (1.0 / lt_chiller_cop + free_fan_overhead))
    p_fanwall_kw = q_air_kw * fanwall_overhead
    p_pump_kw = (q_liquid_kw + q_air_kw) * pump_overhead

    p_cooling_kw = p_ht_reject_kw + p_lt_reject_kw + p_fanwall_kw + p_pump_kw
    p_elec_loss_kw = p_it_kw * elec_loss_frac
    p_misc_kw = p_it_kw * misc_frac
    p_total_kw = p_it_kw + p_cooling_kw + p_elec_loss_kw + p_misc_kw
    pue = p_total_kw / p_it_kw if p_it_kw > 0 else 1.0

    stops = [
        {
            "stop": 1,
            "name": "GPU Cold Plate",
            "temp_c": round(t_coldplate_c, 2),
            "flow_lpm": round(flow_tcs_lpm, 1),
            "heat_kw": round(q_liquid_kw, 1),
            "delta_t_k": round(dt_tcs_k, 2),
            "note": f"Microchannel copper cold plates absorbing {liquid_frac*100:.0f}% of compute heat.",
        },
        {
            "stop": 2,
            "name": "Rack Manifold",
            "temp_c": round(t_tcs_return_c, 2),
            "supply_c": round(ts, 2),
            "return_c": round(t_tcs_return_c, 2),
            "flow_lpm": round(flow_tcs_lpm, 1),
            "heat_kw": round(q_liquid_kw, 1),
            "delta_t_k": round(dt_tcs_k, 2),
            "note": f"{flow_per_rack_lpm:.1f} L/min per rack across {n_racks} NVL72 racks (Q = m*cp*dT).",
        },
        {
            "stop": 3,
            "name": "CDU Heat Exchanger",
            "temp_c": round(t_ht_return_c, 2),
            "supply_c": round(t_ht_supply_c, 2),
            "return_c": round(t_ht_return_c, 2),
            "flow_lpm": round(flow_ht_lpm, 1),
            "heat_kw": round(q_liquid_kw, 1),
            "delta_t_k": round(dt_ht_k, 2),
            "note": f"{cdu_approach_k:.0f} K plate heat-exchanger approach between TCS and HT loops.",
        },
        {
            "stop": 4,
            "name": "Facility Water Loop",
            "temp_c": round(t_ht_supply_c, 2),
            "supply_c": round(t_ht_supply_c, 2),
            "return_c": round(t_ht_return_c, 2),
            "flow_lpm": round(flow_ht_lpm, 1),
            "heat_kw": round(q_liquid_kw, 1),
            "delta_t_k": round(dt_ht_k, 2),
            "note": f"High-temp loop to yard; pump power {p_pump_kw:.1f} kW.",
        },
        {
            "stop": 5,
            "name": "Cooling Yard Chillers",
            "temp_c": round(max(ta + free_approach_k, t_ht_supply_c), 2),
            "flow_lpm": round(flow_ht_lpm, 1),
            "heat_kw": round(q_liquid_kw + q_air_kw, 1),
            "mode": "free-cooling" if ht_free else "mechanical-assist",
            "elec_kw": round(p_ht_reject_kw + p_lt_reject_kw, 1),
            "note": f"HT loop in {'free-cooling' if ht_free else 'mechanical'} mode; LT air loop in {'free-cooling' if lt_free else 'mechanical'} mode.",
        },
        {
            "stop": 6,
            "name": "Outside Air",
            "temp_c": round(ta, 2),
            "flow_lpm": 0.0,
            "heat_kw": round(p_total_kw, 1),
            "pue": round(pue, 4),
            "note": f"Total facility heat rejected to ambient air ({ta:.1f} C) at PUE {pue:.3f}.",
        },
    ]

    return {
        "inputs": {"util": util, "ts_c": ts, "ta_c": ta},
        "it_kw": round(p_it_kw, 2),
        "compute_kw": round(q_compute_kw, 2),
        "net_kw": round(q_net_kw, 2),
        "q_liquid_kw": round(q_liquid_kw, 2),
        "q_air_kw": round(q_air_kw, 2),
        "tcs_supply_c": round(ts, 3),
        "tcs_return_c": round(t_tcs_return_c, 3),
        "dt_tcs_k": round(dt_tcs_k, 3),
        "flow_tcs_lpm": round(flow_tcs_lpm, 3),
        "ht_supply_c": round(t_ht_supply_c, 3),
        "ht_return_c": round(t_ht_return_c, 3),
        "dt_ht_k": round(dt_ht_k, 3),
        "flow_ht_lpm": round(flow_ht_lpm, 3),
        "ht_free_cooling": bool(ht_free),
        "lt_free_cooling": bool(lt_free),
        "p_cooling_kw": round(p_cooling_kw, 2),
        "p_elec_loss_kw": round(p_elec_loss_kw, 2),
        "p_misc_kw": round(p_misc_kw, 2),
        "p_total_kw": round(p_total_kw, 2),
        "pue": round(pue, 4),
        "stops": stops,
    }


def rd110_loop_comparison(model: dict[str, Any]) -> dict[str, Any]:
    """Compare a fixed full-load water balance with the two published loop pairs."""
    # RD110DS rev 3 p. 4. The fraction applies only to the 142 kW racks.
    tcs_supply, tcs_return = 40, 50
    ht_supply, ht_return = 37, 47
    n, rack_kw, capture = 48, 142, 0.87
    # LP2357 table 27. Do not accept an interpolated point as vendor evidence.
    if (model["compute_racks"], model["rack_kw_max"], model["liquid_frac"],
            model["cdu_approach_k"]) != (n, rack_kw, capture, tcs_supply - ht_supply):
        raise ValueError("RD110 full-load comparison needs the published rack and loop inputs")
    rack_lpm = 119
    if [flow for temp, flow in model["flow_table"] if temp == tcs_supply] != [rack_lpm]:
        raise ValueError("Expected one LP2357 rack flow of 119 L/min at 40 C")

    state = solve_cooling_state(model, 1.0, tcs_supply, model["defaults"]["ambient_c"])
    liquid_kw = rack_kw * capture
    rise = tcs_return - tcs_supply
    flow_lpm = 60 * liquid_kw / (RHO_WATER_KG_L * CP_WATER_KJ_KGK * rise)
    return {
        "scope": "full-compute-load", "validation": "not-validated", "checked": "2026-12-26",
        "rd110": {
            "locator": "Schneider Electric, EcoStruxure™ Reference Design 110 (RD110DS), revision 3, p. 4, IT Space",
            "tcs_supply_c": tcs_supply, "tcs_return_c": tcs_return,
            "ht_supply_c": ht_supply, "ht_return_c": ht_return,
            "compute_racks": n, "rack_kw": rack_kw, "liquid_frac": capture,
        },
        "lenovo": {
            "url": "https://lenovopress.lenovo.com/lp2357-lenovo-nvidia-gb300-nvl72-rack-scale-ai",
            "locator": "Lenovo LP2357, 30 Aug 2026, Key features and Water requirements, table 27",
            "supply_c": tcs_supply, "rack_lpm": rack_lpm,
            "note": "Lenovo describes 135 kW TDP and about 90% liquid capture. The simulation combines Lenovo’s flow table with Schneider’s rack heat load.",
        },
        "water_balance": {
            "basis": "estimate", "density_kg_l": RHO_WATER_KG_L, "cp_kj_kg_k": CP_WATER_KJ_KGK,
            "liquid_kw_per_rack": round(liquid_kw, 3),
            "rack_lpm_for_design_rise": round(flow_lpm, 3),
            "hall_lpm_for_design_rise": round(n * flow_lpm, 3),
            "modeled_tcs_return_c": state["tcs_return_c"],
            "modeled_ht_return_c": state["ht_return_c"],
            "note": "The model assumes equal temperature rises on both sides of the CDU. Actual coolant properties, delivered flow and return temperatures are unverified.",
        },
    }


def build_thermal_models() -> dict[str, Any]:
    catalog = json.loads((ROOT / "twins/catalog.json").read_text(encoding="utf-8"))
    twins_out: dict[str, Any] = {}
    gb300_model: dict[str, Any] | None = None

    for entry in catalog:
        if not entry.get("published"):
            continue
        tid = entry["id"]
        ov = TWIN_OVERRIDES.get(tid, {})
        if ov.get("capacity_kind") != "facility" and "it_mw" not in ov:
            raise ValueError(f"{tid}: explicit IT or facility capacity required; no generic capacity default")
        topo_key = ov.get("topology", "air-chiller")
        topo = TOPOLOGY_SPECS[topo_key]

        pue_design = float(ov.get("pue_design", topo["pue_default"]))
        capacity_kind = ov.get("capacity_kind", "it")
        facility_capacity_mw = None
        it_mw_inference = None
        if capacity_kind == "facility":
            facility_capacity_mw = float(ov["facility_capacity_mw"])
            it_mw = facility_capacity_mw / pue_design
            it_mw_basis = "estimate"
            it_mw_inference = "facility_capacity_mw / pue_design"
            capacity_basis = ov.get("capacity_basis", "estimate")
            capacity_note = ov.get("capacity_note", "Facility capacity estimate.")
            it_mw_note = (
                f"Inferred IT design load: {facility_capacity_mw:g} MW facility capacity "
                f"/ assumed PUE {pue_design:g} = {it_mw:.3f} MW IT. "
                "Conditional screening estimate, not a reported IT load or operating demand. "
                + capacity_note
            )
        else:
            it_mw = float(ov["it_mw"])
            it_mw_basis = ov.get("it_mw_basis", "estimate")
            it_mw_note = ov.get("it_mw_note", "Estimated from twin metadata.")
            capacity_basis, capacity_note = it_mw_basis, it_mw_note
        wue_onsite = float(ov.get("wue_onsite_l_per_kwh", topo["wue_onsite_l_per_kwh"]))
        wue_onsite_range = ov.get("wue_onsite_range", topo["wue_onsite_range"])
        liquid_frac = float(ov.get("liquid_frac", topo["liquid_frac"]))

        # Annualized screening water estimate at 75% load factor (clearly labeled estimate)
        load_factor = 0.75
        annual_it_kwh = it_mw * 1000.0 * 8760.0 * load_factor
        annual_total_kwh = annual_it_kwh * pue_design
        annual_onsite_m3 = annual_it_kwh * wue_onsite / 1000.0
        all_grid_m3 = annual_total_kwh * WUE_GRID_DEFAULT["value"] / 1000.0
        # An installed generator count does not establish annual dispatch. Keep
        # unknown grid/on-site generation shares unknown rather than treating all
        # facility electricity as grid electricity or treating unknown as zero.
        grid_fraction = ov.get("grid_fraction", 1.0)
        if grid_fraction is not None and (
            type(grid_fraction) not in (int, float)
            or not math.isfinite(grid_fraction) or not 0 <= grid_fraction <= 1
        ):
            raise ValueError(f"{tid}: grid_fraction must be between zero and one, or null")
        annual_grid_m3 = None if grid_fraction is None else all_grid_m3 * grid_fraction
        supply_scope = "unknown-mix" if grid_fraction is None else "all-grid-scenario" if grid_fraction == 1 else "specified-grid-share-scenario"
        supply_note = (
            "On-site generation is included in the site inventory, but annual grid and on-site dispatch shares are unknown. "
            "Grid-attributed water is unknown; the all-grid value is a separate hypothetical scenario."
            if grid_fraction is None else
            f"Scenario assumes {100 * grid_fraction:g}% of facility electricity comes from the grid; this is not a verified supply mix."
        ) + " On-site generation water is not modeled; on-site cooling water is separate."
        if ov.get("electricity_supply_note"):
            supply_note = ov["electricity_supply_note"] + " " + supply_note

        rec: dict[str, Any] = {
            "id": tid,
            "title": entry["title"],
            "kind": entry["kind"],
            "builder": entry["builder"],
            "capacity_kind": capacity_kind,
            "facility_capacity_mw": facility_capacity_mw,
            "capacity_basis": capacity_basis,
            "capacity_note": capacity_note,
            "it_mw": round(it_mw, 6),
            "it_mw_basis": it_mw_basis,
            "it_mw_note": it_mw_note,
            "it_mw_inference": it_mw_inference,
            "topology": topo_key,
            "topology_label": topo["label"],
            "topology_basis": ov.get("topology_basis", "estimate"),
            "topology_note": topo["note"],
            "liquid_frac": round(liquid_frac, 3),
            "pue_design": round(pue_design, 3),
            "pue_basis": "estimate",
            "electricity_supply": {
                "grid_fraction": grid_fraction,
                "basis": "unknown" if grid_fraction is None else "estimate",
                "scope": supply_scope,
                "note": supply_note,
            },
            "wue_onsite": {
                "value": round(wue_onsite, 3),
                "range": wue_onsite_range,
                "unit": "L/kWh",
                "basis": "estimate",
                "note": ov.get("wue_onsite_note", topo["note"]),
            },
            "wue_grid": {
                "value": WUE_GRID_DEFAULT["value"],
                "range": WUE_GRID_DEFAULT["range"],
                "unit": "L/kWh",
                "basis": "estimate",
                "scope": "grid-electricity-only",
                "source": WUE_GRID_DEFAULT["source"],
                "note": ov.get("wue_grid_note", WUE_GRID_DEFAULT["source"]),
            },
            "annual_water_est": {
                "load_factor": load_factor,
                "onsite_m3_per_yr": round(annual_onsite_m3, 0),
                "grid_m3_per_yr": None if annual_grid_m3 is None else round(annual_grid_m3, 0),
                "grid_scope": supply_scope,
                "all_grid_scenario_m3_per_yr": round(all_grid_m3, 0),
                "basis": "estimate",
            },
        }
        for key in ("capacity_scope", "model_scope", "pue_note", "annual_pue_design"):
            if key in ov:
                rec[key] = ov[key]

        if tid == "amd-helios-rd121":
            power = json.loads((ROOT / "twins" / tid / "power.json").read_text(encoding="utf-8"))
            design = power.get("storage_design")
            if design is not None:
                rec["liquid_frac"] = round(design["ai_liquid_fraction"], 3)
                rec["liquid_frac_scope"] = "AI rack heat only (RD121DS revision 0, p. 9)"

        if tid == "gb300-nvl72-hall":
            scene = load_scene_js(ROOT / "twins/gb300-nvl72-hall/out/scene.js")
            gb300_model = scene["meta"]["model"]
            rec["model"] = gb300_model
            rec["loop_comparison"] = rd110_loop_comparison(gb300_model)
            defs = gb300_model["defaults"]
            rec["follow_the_heat"] = solve_cooling_state(
                gb300_model, util=1.0, ts=defs["supply_c"], ta=defs["ambient_c"]
            )
            # Also precompute a few key states for instant UI inspection
            rec["states_sample"] = {
                "default_design": solve_cooling_state(gb300_model, 1.0, defs["supply_c"], defs["ambient_c"]),
                "hot_day_full": solve_cooling_state(gb300_model, 1.0, 40.0, 38.0),
                "warm_water_45": solve_cooling_state(gb300_model, 1.0, 45.0, 25.0),
                "half_load_mild": solve_cooling_state(gb300_model, 0.5, 35.0, 15.0),
            }

        twins_out[tid] = rec

    return {
        "meta": {
            "generated_by": "tools/physics.py",
            "cp_water_kj_kgk": CP_WATER_KJ_KGK,
            "wue_grid_default": WUE_GRID_DEFAULT,
            "twin_count": len(twins_out),
            "note": "Screening-level physics & water estimates. Values tagged confirmed/reported/estimate; not measured operational telemetry.",
        },
        "topologies": TOPOLOGY_SPECS,
        "twins": twins_out,
    }


def extract_hall_heat_sources(scene: dict[str, Any], nx: int, ny: int, nz: int) -> dict[str, Any]:
    """Map actual compute tray & network rack coordinates from scene.js into voxel grid."""
    import numpy as np
    tkeys = {t["key"]: i for i, t in enumerate(scene["types"])}
    hall_idx = tkeys["zone_hall"]
    hall_part = next(p for p in scene["parts"] if p[0] == hall_idx)
    hx_c, _, hz_c, hsx, _, hsz = hall_part[1], hall_part[2], hall_part[3], hall_part[4], hall_part[5], hall_part[6]
    x0, x1 = hx_c - hsx / 2.0, hx_c + hsx / 2.0
    y0, y1 = 0.0, 5.0
    z0, z1 = hz_c - hsz / 2.0, hz_c + hsz / 2.0

    dx = (x1 - x0) / nx
    dy = (y1 - y0) / ny
    dz = (z1 - z0) / nz

    compute_field = np.zeros((nx, ny, nz), dtype=np.float64)
    net_field = np.zeros((nx, ny, nz), dtype=np.float64)

    comp_idx = tkeys["compute"]
    net_idx = tkeys["netrack"]

    def deposit(field: np.ndarray, x: float, y: float, z: float, weight: float = 1.0) -> None:
        i = int(np.clip((x - x0) / dx, 0, nx - 1))
        j = int(np.clip((y - y0) / dy, 0, ny - 1))
        k = int(np.clip((z - z0) / dz, 0, nz - 1))
        field[i, j, k] += weight

    n_comp = 0
    n_net = 0
    for p in scene["parts"]:
        ti = p[0]
        if ti == comp_idx:
            deposit(compute_field, p[1], p[2], p[3], 1.0)
            n_comp += 1
        elif ti == net_idx:
            # Distribute network rack height vertically over ~0.3 to 2.1 m
            for frac in (0.2, 0.4, 0.6, 0.8):
                deposit(net_field, p[1], 0.1 + frac * 2.1, p[3], 0.25)
            n_net += 1

    # Normalize to unit integral so multiplying by total air-side kW gives exact energy conservation
    if compute_field.sum() > 0:
        compute_field /= compute_field.sum()
    if net_field.sum() > 0:
        net_field /= net_field.sum()

    return {
        "bounds": {"x0": x0, "x1": x1, "y0": y0, "y1": y1, "z0": z0, "z1": z1},
        "dims": (nx, ny, nz),
        "dx": dx, "dy": dy, "dz": dz,
        "compute_weights": compute_field,
        "net_weights": net_field,
        "n_compute_parts": n_comp,
        "n_net_parts": n_net,
    }


def solve_hall_3d(
    grid: dict[str, Any],
    model: dict[str, Any],
    util: float,
    ts: float,
    ta: float,
) -> np.ndarray:
    """Steady-state 3D finite-volume advection-diffusion solve over the data hall.

    Returns flattened temperature field T (C) of length nx * ny * nz (C-order: i, j, k).
    """
    import numpy as np
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import spsolve
    nx, ny, nz = grid["dims"]
    dx, dy, dz = grid["dx"], grid["dy"], grid["dz"]
    vol = dx * dy * dz
    n_vox = nx * ny * nz

    def idx(i: int, j: int, k: int) -> int:
        return (i * ny + j) * nz + k

    # Air-side heat load from the single checked-numbers model
    q_comp_air_kw = float(model["compute_racks"]) * float(model["rack_kw_max"]) * util * (1.0 - float(model["liquid_frac"]))
    q_net_air_kw = float(model["other_it_kw"]) * (0.4 + 0.6 * util)
    q_vox_kw = q_comp_air_kw * grid["compute_weights"] + q_net_air_kw * grid["net_weights"]

    # Boundary conditions:
    # Fan-wall coil supply baseline is lt_supply_c (23 C), with gentle coupling to liquid loop ts and ambient ta.
    t_fan_sup = float(model["lt_supply_c"]) + 0.08 * (ts - 35.0) + 0.14 * (ta - 25.0)
    # Envelope heat exchange with exterior ambient (moderate conductance)
    h_env = 0.015  # kW / (m^2 * K) equivalent

    # Velocity field (m/s): fan walls push air inward from x=x0 and x=x1 at mid-lower height;
    # hot air rises toward ceiling plenum (j = ny - 1). Calibrated to ~140 m^3/s fan-wall flow
    # for 1.6 MW air load (typical hot-aisle return ~35-45 C, cold aisle ~23-27 C).
    v_scale = 0.60 + 0.40 * util
    diff_coeff = 1.60 + 0.80 * util  # effective turbulent eddy diffusivity (m^2 / s)
    rho_cp = RHO_AIR_KG_M3 * CP_AIR_KJ_KGK  # kJ / (m^3 * K)

    A = lil_matrix((n_vox, n_vox), dtype=np.float64)
    b = np.zeros(n_vox, dtype=np.float64)

    # Precompute diffusive face conductances: k_eff * area / dist (kW/K)
    gx_diff = rho_cp * diff_coeff * (dy * dz) / dx
    gy_diff = rho_cp * diff_coeff * (dx * dz) / dy
    gz_diff = rho_cp * diff_coeff * (dx * dy) / dz

    # Ceiling exhaust conductance (m^3/s * rho_cp)
    h_ceil = rho_cp * (0.95 * v_scale) * (dx * dz)
    # Fan-wall inlet conductance on x-boundaries (height <= 3.5 m)
    h_fan = rho_cp * (2.20 * v_scale) * (dy * dz)

    for i in range(nx):
        x_frac = (i + 0.5) / nx
        # Inward airflow from west (x_frac < 0.5) and east (x_frac > 0.5)
        vx_dir = (0.5 - x_frac) * 1.4 * v_scale
        # Stronger buoyancy lift in central rack/hot-aisle band
        rack_band_x = math.exp(-((x_frac - 0.5) / 0.22) ** 2)
        for j in range(ny):
            y_frac = (j + 0.5) / ny
            vy_up = (0.18 + 0.55 * rack_band_x * (0.5 + 0.5 * math.sin(math.pi * y_frac))) * v_scale
            for k in range(nz):
                p = idx(i, j, k)
                diag = 0.0
                rhs = q_vox_kw[i, j, k]

                # --- X faces ---
                if i > 0:
                    q = idx(i - 1, j, k)
                    c_adv = rho_cp * (dy * dz) * max(vx_dir, 0.0)
                    A[p, q] -= gx_diff + c_adv
                    diag += gx_diff + c_adv
                else:
                    # West boundary: fan wall for y <= 3.5 m
                    y_mid = (j + 0.5) * dy
                    if y_mid <= 3.5:
                        diag += h_fan
                        rhs += h_fan * t_fan_sup
                    else:
                        g_e = h_env * (dy * dz)
                        diag += g_e
                        rhs += g_e * ta

                if i < nx - 1:
                    q = idx(i + 1, j, k)
                    c_adv = rho_cp * (dy * dz) * max(-vx_dir, 0.0)
                    A[p, q] -= gx_diff + c_adv
                    diag += gx_diff + c_adv
                else:
                    y_mid = (j + 0.5) * dy
                    if y_mid <= 3.5:
                        diag += h_fan
                        rhs += h_fan * t_fan_sup
                    else:
                        g_e = h_env * (dy * dz)
                        diag += g_e
                        rhs += g_e * ta

                # --- Y faces ---
                if j > 0:
                    q = idx(i, j - 1, k)
                    c_adv = rho_cp * (dx * dz) * max(vy_up, 0.0)
                    A[p, q] -= gy_diff + c_adv
                    diag += gy_diff + c_adv
                else:
                    # Slab floor slightly coupled toward hall supply temperature
                    g_f = 0.008 * (dx * dz)
                    diag += g_f
                    rhs += g_f * (t_fan_sup + 0.1 * (ta - 25.0))

                if j < ny - 1:
                    q = idx(i, j + 1, k)
                    c_adv = rho_cp * (dx * dz) * max(-vy_up, 0.0)
                    A[p, q] -= gy_diff + c_adv
                    diag += gy_diff + c_adv
                else:
                    # Ceiling plenum return exhaust (weakly anchored to ambient-influenced return air)
                    diag += h_ceil
                    rhs += h_ceil * (t_fan_sup + 2.5 * util)

                # --- Z faces ---
                if k > 0:
                    q = idx(i, j, k - 1)
                    A[p, q] -= gz_diff
                    diag += gz_diff
                else:
                    g_e = h_env * (dx * dy)
                    diag += g_e
                    rhs += g_e * ta

                if k < nz - 1:
                    q = idx(i, j, k + 1)
                    A[p, q] -= gz_diff
                    diag += gz_diff
                else:
                    g_e = h_env * (dx * dy)
                    diag += g_e
                    rhs += g_e * ta

                A[p, p] = diag
                b[p] = rhs

    T = spsolve(A.tocsr(), b)
    return T


def build_pod_surrogate(model: dict[str, Any]) -> tuple[dict[str, Any], float]:
    """Sweep 60 operating points, extract mean + top K=6 POD modes, quantize compactly."""
    import numpy as np
    scene = load_scene_js(ROOT / "twins/gb300-nvl72-hall/out/scene.js")
    nx, ny, nz = 24, 10, 16
    grid = extract_hall_heat_sources(scene, nx, ny, nz)

    utils = [0.1, 0.4, 0.7, 1.0]
    ts_list = [25.0, 35.0, 45.0]
    ta_list = [-5.0, 10.0, 25.0, 40.0, 45.0]

    snapshots = []
    params = []
    for u in utils:
        for ts in ts_list:
            for ta in ta_list:
                T = solve_hall_3d(grid, model, u, ts, ta)
                snapshots.append(T)
                params.append([u, ts, ta])

    S = np.column_stack(snapshots)  # (N_vox, 60)
    mean_field = S.mean(axis=1)
    X = S - mean_field[:, None]

    U, s, Vt = np.linalg.svd(X, full_matrices=False)
    K = 6
    modes = U[:, :K]                        # (N_vox, K)
    weights = (s[:K, None] * Vt[:K, :]).T   # (60, K)

    # Quantize mean_field as int16 in centi-C (0.01 C precision)
    mean_q = np.clip(np.rint(mean_field * 100.0), -32768, 32767).astype("<i2")
    mean_scale = 0.01

    # Quantize each spatial mode as int8 scaled to [-127, 127]
    modes_q_list = []
    mode_scales = []
    modes_deq = np.zeros_like(modes)
    for k_i in range(K):
        mk = modes[:, k_i]
        m_abs = float(np.max(np.abs(mk)))
        scale = m_abs / 127.0 if m_abs > 0 else 1.0
        q = np.clip(np.rint(mk / scale), -127, 127).astype("i1")
        modes_q_list.append(base64.b64encode(q.tobytes()).decode("ascii"))
        mode_scales.append(round(scale, 7))
        modes_deq[:, k_i] = q.astype(np.float64) * scale

    # Measure quantized POD reconstruction RMSE across all 60 snapshots
    mean_deq = mean_q.astype(np.float64) * mean_scale
    S_rec = mean_deq[:, None] + modes_deq @ weights.T
    rmse = float(np.sqrt(np.mean((S - S_rec) ** 2)))
    max_err = float(np.max(np.abs(S - S_rec)))
    energy_retained = float(np.sum(s[:K] ** 2) / np.sum(s ** 2)) if np.sum(s ** 2) > 0 else 1.0

    # Round weights cleanly for compact JS
    weights_rounded = [[round(float(w), 4) for w in row] for row in weights]

    pod_data = {
        "twin": "gb300-nvl72-hall",
        "method": "3D finite-volume steady-state advection-diffusion + SVD/POD",
        "dims": [nx, ny, nz],
        "bounds": {k: round(float(v), 3) for k, v in grid["bounds"].items()},
        "grid_spacing_m": [round(grid["dx"], 4), round(grid["dy"], 4), round(grid["dz"], 4)],
        "axes": {"util": utils, "ts": ts_list, "ta": ta_list},
        "k_modes": K,
        "mean_scale": mean_scale,
        "mean_i16_b64": base64.b64encode(mean_q.tobytes()).decode("ascii"),
        "mode_scales": mode_scales,
        "modes_i8_b64": modes_q_list,
        "weights": weights_rounded,  # 60 x K, order: for u in util: for ts in ts: for ta in ta
        "stats": {
            "n_snapshots": len(snapshots),
            "n_voxels": nx * ny * nz,
            "n_compute_parts": grid["n_compute_parts"],
            "n_net_parts": grid["n_net_parts"],
            "t_min_c": round(float(S.min()), 2),
            "t_max_c": round(float(S.max()), 2),
            "rmse_c": round(rmse, 4),
            "max_err_c": round(max_err, 4),
            "energy_retained": round(energy_retained, 6),
        },
        "note": "Real 3D advection-diffusion reduced-order surrogate for screening visualization; not a full CFD simulation.",
    }
    return pod_data, rmse


def write_js(path: Path, var_name: str, payload: dict[str, Any]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = f"window.{var_name} = {json.dumps(payload, separators=(',', ':'))};\n"
    path.write_text(text, encoding="utf-8")
    return len(text.encode("utf-8"))


def main() -> None:
    thermal = build_thermal_models()
    tm_path = ROOT / "data/thermal-models.js"
    tm_bytes = write_js(tm_path, "THERMAL_MODELS", thermal)
    print(f"wrote {tm_path.relative_to(ROOT)}: {tm_bytes / 1024:.1f} KB ({thermal['meta']['twin_count']} twins)")

    gb300_model = thermal["twins"]["gb300-nvl72-hall"]["model"]
    pod_data, rmse = build_pod_surrogate(gb300_model)
    pod_path = ROOT / "data/pod-gb300-nvl72-hall.js"
    pod_bytes = write_js(pod_path, "POD_THERMAL", pod_data)
    st = pod_data["stats"]
    print(
        f"wrote {pod_path.relative_to(ROOT)}: {pod_bytes / 1024:.1f} KB | "
        f"dims={pod_data['dims']} K={pod_data['k_modes']} | "
        f"T=[{st['t_min_c']}, {st['t_max_c']}] C | "
        f"RMSE={rmse:.4f} C (max {st['max_err_c']:.4f} C) | "
        f"energy={st['energy_retained']*100:.3f}%"
    )


if __name__ == "__main__":
    main()
