"""Building blocks for modular and prefabricated twins: factory-built modules, skids and delivery.

A module is a box on a steel skid base with lifting points, service doors on its long sides and optional
roof equipment. Every module is drawn in one type per kind (so parts.csv counts modules) and grouped with a
label that names its phase, so the viewer can pick any one module and see where it belongs.

Phasing: modules in a later, not yet built phase use a "future" type (a translucent ghost of the same size),
so the twin shows the whole build-out and the first phase together. Counts in parts.csv then split
built and future modules.

Delivery: truck(t, ...) draws a lowboy trailer carrying one module, for the staging area and a crane pad.
"""

SKID_H = 0.25


def define_prefab_types(t):
    d = t.deftype
    d("skid", "Module steel skid base", "structure", (0.30, 0.31, 0.33), nopick=1)
    d("door", "Module service door", "structure", (0.48, 0.50, 0.53), nopick=1)
    d("future", "Future phase module (not yet built)", "structure", (0.55, 0.70, 0.95), alpha=0.18,
      spec="footprint reserved for a later phase; same size as the built module", confidence="estimate")
    d("truck", "Delivery truck with module on a lowboy trailer", "site", (0.85, 0.30, 0.20),
      spec="shown for scale: modules ship as oversize road loads", confidence="estimate")
    d("cargo", "Module or skid in transit", "site", (0.92, 0.93, 0.92),
      spec="the same factory-built unit as on site, counted separately so it is not double counted", confidence="estimate")
    d("crane", "Mobile crane for setting modules", "site", (0.95, 0.75, 0.10), spec="shown for scale", confidence="estimate")


def module(t, tkey, x0, z0, L, W, H, label, along="x", doors=2, skid=True):
    """Factory-built module from its min corner (x0, z0) at grade, length L along `along`, width W, height H."""
    sx, sz = (L, W) if along == "x" else (W, L)
    y0 = 0.0
    if skid:
        t.box0("skid", x0, 0.0, z0, sx, SKID_H, sz, group=label)
        y0 = SKID_H
    t.box0(tkey, x0 + 0.02, y0, z0 + 0.02, sx - 0.04, H - y0, sz - 0.04, group=label)
    for k in range(doors):
        f = (k + 1) / (doors + 1)
        if along == "x":
            for zz in (z0 - 0.01, z0 + sz - 0.03):
                t.box0("door", x0 + f * sx - 0.45, y0 + 0.05, zz, 0.9, 2.1, 0.04, group=label)
        else:
            for xx in (x0 - 0.01, x0 + sx - 0.03):
                t.box0("door", xx, y0 + 0.05, z0 + f * sz - 0.45, 0.04, 2.1, 0.9, group=label)
    return (x0, z0, x0 + sx, z0 + sz, H)


def ghost(t, x0, z0, L, W, H, label, along="x"):
    sx, sz = (L, W) if along == "x" else (W, L)
    t.box0("future", x0, 0.0, z0, sx, H, sz, group=label)


def roof_fans(t, tkey, x0, z0, sx, sz, top, n_along, n_across, dia=0.9, label=None):
    for a in range(n_along):
        for b in range(n_across):
            cx = x0 + (a + 0.5) * sx / n_along
            cz = z0 + (b + 0.5) * sz / n_across
            t.cyl(tkey, cx, top + 0.12, cz, dia, 0.24, group=label)


def truck(t, x0, z0, L=16.0, label="Delivery truck", cargo=None):
    """Tractor and lowboy along +x from (x0, z0); cargo = (name, length, width, height) of the module carried (type "cargo")."""
    t.box0("truck", x0, 0.0, z0, 2.6, 3.2, 2.5, group=label)              # tractor cab
    t.box0("truck", x0 + 2.8, 0.4, z0, L - 2.8, 0.5, 2.5, group=label)     # trailer deck
    if cargo:
        _, cl, cw, ch = cargo
        t.box0("cargo", x0 + 3.2, 0.9, z0 + (2.5 - cw) / 2, min(cl, L - 3.4), ch, cw, group=label)


def crane(t, x, z, boom=30.0, label="Mobile crane"):
    t.box0("crane", x - 4.0, 0.0, z - 1.4, 8.0, 2.8, 2.8, group=label)
    t.box0("crane", x - 0.8, 2.8, z - 0.8, 1.6, 1.4, 1.6, group=label)
    t.box0("crane", x - 0.3, 4.2, z - 0.3, 0.6, boom * 0.7, 0.6, group=label)


def finish(t, root, here):
    """Attach BOM names and prices (data/bom-<id>.json) and the power study (data/loadflow-<id>.json), then export."""
    import json
    import os
    bom_path = os.path.join(root, "data", "bom-%s.json" % t.id)
    items = {i["id"]: i for i in json.load(open(bom_path))["items"]} if os.path.exists(bom_path) else {}
    fmt = lambda v: "$" + format(int(round(v)), ",")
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
            ty["info"]["unit_cost_usd"] = (fmt(lo) if (hi is None or hi == lo) else fmt(lo) + " to " + fmt(hi)) + (
                "" if it.get("price_unit", "each") == "each" else " " + it["price_unit"])
        ty["info"]["bom_id"] = it["id"]
        ty["info"]["bom"] = it["name"]
    power_path = os.path.join(root, "data", "loadflow-%s.json" % t.id)
    if os.path.exists(power_path):
        t.meta["power"] = json.load(open(power_path))
    return t.write_all(os.path.join(here, "out"))


def rack_facing_x(t, xc, zc, f, label, rw=0.600, rd=1.200, rh=2.294, layout=None):
    """Shared NVL72 rack (tools/blocks.py) for rows that run north-south: its front faces +X (f=+1) or -X (f=-1).
    Draws the block into a scratch twin facing Z and swaps X and Z about the rack centre. Needs define_rack_types(t)."""
    from twinlib import Twin
    from blocks import define_rack_types, nvl72_rack
    scratch = Twin("tmp", "tmp")
    define_rack_types(scratch)
    nvl72_rack(scratch, 0.0, 0.0, f, label, rw, rd, rh, layout=layout)
    g = t.group(label)
    for p in scratch.parts:
        q = dict(p)
        x, y, z = p["p"]
        q["p"] = (xc + z, y, zc + x)
        if "a" in p:
            q["a"] = {0: 2, 1: 1, 2: 0}[p["a"]]
        else:
            q["s"] = (p["s"][2], p["s"][1], p["s"][0])
        q["g"] = g
        t.parts.append(q)
