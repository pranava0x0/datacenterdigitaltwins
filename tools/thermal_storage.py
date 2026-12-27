"""Nominal water storage at IT heat load, with no transfer between facility loops."""
import math

L_PER_US_GAL = 3.785411784
WATER_KG_PER_L = 1.0
WATER_CP_KJ_PER_KG_K = 4.186


def _number(value, label):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"Expected a finite number for {label}")
    return value


def isolated_storage(design, ai_kw, support_kw):
    """Return the first exhausted loaded tank. Missing designs have no estimate."""
    if design is None:
        return None
    if not isinstance(design, dict):
        raise ValueError("Expected a storage design")
    fraction = _number(design.get("ai_liquid_fraction"), "AI liquid fraction")
    if not 0 <= fraction <= 1:
        raise ValueError("AI liquid fraction must be in [0, 1]")
    if _number(ai_kw, "AI kW") < 0 or _number(support_kw, "support kW") < 0:
        raise ValueError("Rack heat must be nonnegative")

    # Use full precision for duration. Assign the displayed rounding residual
    # to LT so the two displayed loads sum to the displayed IT load.
    displayed_total = round(ai_kw + support_kw, 2)
    ht = ai_kw * fraction
    lt = ai_kw * (1 - fraction) + support_kw
    displayed_ht = round(ht, 2)
    displayed_lt = round(displayed_total - displayed_ht, 2)
    result = {
        "basis": "nominal-water-at-it-load", "validation": "not-validated",
        "water_cp_kj_kg_k": WATER_CP_KJ_PER_KG_K, "water_kg_l": WATER_KG_PER_L,
        "it_kw": displayed_total, "support_kw": round(support_kw, 2),
        "support_heat_loop": "lt",
    }
    runtimes = {}
    for key, heat, displayed in (("ht", ht, displayed_ht), ("lt", lt, displayed_lt)):
        tank = design.get(key)
        if not isinstance(tank, dict):
            raise ValueError(f"Missing {key} facility tank")
        gallons = _number(tank.get("us_gal"), f"{key} US gallons")
        rise = _number(tank.get("return_c"), f"{key} return") - _number(tank.get("supply_c"), f"{key} supply")
        if gallons < 0 or rise < 0:
            raise ValueError(f"Negative {key} volume or temperature rise")
        energy = gallons * L_PER_US_GAL * WATER_KG_PER_L * WATER_CP_KJ_PER_KG_K * rise / 3600
        # A loaded empty tank lasts zero minutes. An idle tank imposes no limit.
        if heat > 0:
            runtimes[key] = energy * 60 / heat
        result[key] = {
            "heat_kw": displayed,
            "delta_k": rise, "energy_kwh": round(energy, 3),
            "runtime_min": round(runtimes[key], 3) if key in runtimes else None,
        }
    first = min(runtimes.values(), default=None)
    result["runtime_min"] = round(first, 3) if first is not None else None
    result["limiting_loops"] = [key for key, minutes in runtimes.items() if minutes == first]
    return result
