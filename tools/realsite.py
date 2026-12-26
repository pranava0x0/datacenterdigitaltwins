#!/usr/bin/env python3
"""Real-site twins for the noise study, built from outside: OpenStreetMap, satellite imagery and public records.

Two steps per site:

  python3 tools/realsite.py fetch <id> <lat> <lon> [half_size_m]
      OpenStreetMap buildings and homes within about 900 m (Overpass API) -> twins/<id>/osm_geom.json, with the
      data center building(s) found by tag or size. Esri World Imagery tiles at zoom 19 (about 0.23 m per pixel at
      39 N) -> scratchpad folder printed at the end, plus an annotated overview in renders/<id>/.

  python3 tools/realsite.py build <id>
      Reads twins/<id>/site.json (equipment counts and positions estimated from the imagery and records, each with a
      source) and twins/<id>/osm_geom.json, writes the twin (twins/<id>/out/*) and twins/<id>/noise.json, so that
      `python3 tools/noise.py <id>` runs it.

Local coordinates: metres east (x) and north (z) of the site's lat/lon. Buildings are drawn axis-aligned.
site.json fields (all positions in local metres):
  title, subtitle, lat, lon, height_m, fence [x0, z0, x1, z1],
  roof_units {count, rows?}, gens [{x0, z0, x1, z1, count}], turbines [{x, z}], turbine_mw,
  screens [{x0, z0, x1, z1, h}], transformers [{x, z}], cooling_towers [{x, z}], notes, sources [{what, url, confidence}]
Imagery reading and the scripts run in the main session; downloaded files are only ever read as data.
"""
import json
import math
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
UA = "dc-twin-research/1.0"
SCRATCH = os.environ.get("TWIN_SCRATCH", "/tmp")


def local(lat0, lon0):
    return (lambda lon: (lon - lon0) * 111320 * math.cos(math.radians(lat0))), (lambda lat: (lat - lat0) * 110540)


def fetch(sid, lat, lon, half=420):
    mx, my = local(lat, lon)
    R = max(900, int(half) + 600)                     # a large campus needs homes 600 m past its far edge
    q = ('[out:json][timeout:240];(way(around:{R},%f,%f)["building"];way(around:{R},%f,%f)["landuse"];way(around:{R},%f,%f)["natural"~"wood|scrub"];'
         'way(around:{R},%f,%f)["highway"~"motorway|trunk|primary|secondary|tertiary|residential|unclassified|service"];);out geom tags;'.replace("{R}", str(R)) % ((lat, lon) * 4))
    raw = None
    for attempt in range(6):
        r = subprocess.run(["curl", "-s", "-G", "https://overpass-api.de/api/interpreter", "-H", "User-Agent: " + UA, "--data-urlencode", "data=" + q],
                           capture_output=True, text=True)
        try:
            raw = json.loads(r.stdout)
            break
        except ValueError:
            time.sleep(10 * (attempt + 1))
    if raw is None:
        raise SystemExit("Overpass did not answer; try again later")
    els = raw["elements"]

    def poly(e):
        return [(round(mx(p["lon"]), 1), round(my(p["lat"]), 1)) for p in e["geometry"]]

    def area(P):
        return 0.5 * abs(sum(P[i][0] * P[i + 1][1] - P[i + 1][0] * P[i][1] for i in range(len(P) - 1)))

    dcs = []
    for e in els:
        t = e.get("tags", {})
        if e["type"] == "way" and t.get("building"):
            P = poly(e)
            a = area(P)
            cx, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
            if t.get("building") == "data_center" or (a > 4000 and math.hypot(cx, cz) < half and t.get("building") in ("industrial", "commercial", "yes", "warehouse")):
                dcs.append(dict(name=t.get("name") or t.get("operator") or "", tag=t.get("building"), area=round(a), poly=P, cx=round(cx), cz=round(cz)))
    dcs.sort(key=lambda b: math.hypot(b["cx"], b["cz"]))

    def segd(px, py, a, b):
        (x1, y1), (x2, y2) = a, b
        dx, dy = x2 - x1, y2 - y1
        t_ = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy or 1)))
        return math.hypot(px - x1 - t_ * dx, py - y1 - t_ * dy)

    near = [b for b in dcs if math.hypot(b["cx"], b["cz"]) < half][:60] or dcs[:1]
    homes = []
    for e in els:
        t = e.get("tags", {})
        if e["type"] == "way" and t.get("building") in ("house", "terrace", "apartments", "detached", "semidetached_house", "residential", "bungalow"):
            P = poly(e)
            cx, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
            d = min(min(segd(cx, cz, B["poly"][i], B["poly"][i + 1]) for i in range(len(B["poly"]) - 1)) for B in near) if near else math.hypot(cx, cz)
            homes.append((round(d), t["building"], round(cx), round(cz)))
    if len(homes) < 25:      # many areas tag houses only as building=yes: count small untagged buildings as probable homes
        for e in els:
            t = e.get("tags", {})
            if e["type"] == "way" and t.get("building") == "yes" and not t.get("name"):
                P = poly(e)
                a = area(P)
                if 50 <= a <= 450:
                    cx, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
                    d = min(min(segd(cx, cz, B["poly"][i], B["poly"][i + 1]) for i in range(len(B["poly"]) - 1)) for B in near) if near else math.hypot(cx, cz)
                    homes.append((round(d), "probable home (untagged building)", round(cx), round(cz)))
    homes.sort()
    rot = 0.0
    if near:
        P = near[0]["poly"]
        e = max(range(len(P) - 1), key=lambda i: math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]))
        ang = math.degrees(math.atan2(P[e + 1][1] - P[e][1], P[e + 1][0] - P[e][0])) % 90
        rot = ang if ang <= 45 else ang - 90             # rotate by -rot so that edge is axis-aligned
        if abs(rot) < 4:
            rot = 0.0
    c, s_ = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))
    R = lambda x, z: (round(x * c - z * s_, 1), round(x * s_ + z * c, 1))
    for b in near:
        b["poly_geo"] = b["poly"]
        b["poly"] = [R(*p) for p in b["poly"]]
    homes = [(d, k, *R(x, z)) for d, k, x, z in homes]
    # roads, woodland and other large buildings, in the same turned frame
    roads, woods, structures = [], [], []
    dc_ids = {id(b) for b in near}
    for e in els:
        t = e.get("tags", {})
        if e["type"] != "way" or "geometry" not in e:
            continue
        if t.get("highway"):
            roads.append(dict(kind=t["highway"], name=t.get("name", ""), pts=[R(*p) for p in poly(e)]))
        elif t.get("landuse") == "forest" or t.get("natural") in ("wood", "scrub"):
            P = poly(e)
            if area(P) > 2000:
                woods.append(dict(kind=t.get("natural") or "forest", pts=[R(*p) for p in P], area=round(area(P))))
        elif t.get("building") and t.get("building") not in ("house", "terrace", "apartments", "detached", "garage", "shed", "residential", "semidetached_house", "bungalow"):
            P = poly(e)
            a = area(P)
            cx, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
            if a > 1500 and math.hypot(cx, cz) < 650 and not any(abs(b["cx"] - cx) < 3 and abs(b["cz"] - cz) < 3 for b in near):
                structures.append(dict(name=t.get("name", ""), tag=t["building"], area=round(a), poly=[R(*p) for p in P], levels=t.get("building:levels"), height=t.get("height")))
    os.makedirs(os.path.join(ROOT, "twins", sid), exist_ok=True)
    json.dump(dict(lat=lat, lon=lon, rotation_deg=round(rot, 1), buildings=near, homes=homes, roads=roads, woods=woods, structures=structures),
              open(os.path.join(ROOT, "twins", sid, "osm_geom.json"), "w"))
    print("roads %d, woodland areas %d (%d m2), other large buildings %d" % (len(roads), len(woods), sum(w["area"] for w in woods), len(structures)))
    print("rotation: %.1f degrees (site drawn turned so the main building is square to the axes)" % rot)
    print("%s: %d data center or large buildings near the point, %d homes; nearest homes (m from a building wall): %s" % (
        sid, len(near), len(homes), [h[0] for h in homes[:8]]))
    for b in near:
        print("  building %-28s %-12s %6d m2 centre (%d, %d)" % (b["name"][:28], b["tag"], b["area"], b["cx"], b["cz"]))

    # imagery: 9 x 9 tiles at zoom 19 around the point
    z, n = 19, 2 ** 19
    xt = (lon + 180) / 360 * n
    yt = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    k = 9
    x0, y0 = int(xt) - k // 2, int(yt) - k // 2
    tdir = os.path.join(SCRATCH, "realsite", sid, "tiles")
    os.makedirs(tdir, exist_ok=True)
    for x in range(x0, x0 + k):
        for y in range(y0, y0 + k):
            f = os.path.join(tdir, "%d_%d_%d.jpg" % (z, x, y))
            if not os.path.exists(f):
                subprocess.run(["curl", "-s", "-H", "User-Agent: " + UA, "-o", f, "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/%d/%d/%d" % (z, y, x)])
    mpp = 156543.03 * math.cos(math.radians(lat)) / n
    meta = dict(z=z, x0=x0, y0=y0, k=k, xt=xt, yt=yt, mpp=mpp, tiles=tdir, out=os.path.join(SCRATCH, "realsite", sid))
    json.dump(meta, open(os.path.join(SCRATCH, "realsite", sid, "meta.json"), "w"))
    # stitching runs in an isolated interpreter (the tiles are downloaded data)
    subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "realsite_stitch.py"), os.path.join(SCRATCH, "realsite", sid, "meta.json"),
                    os.path.join(ROOT, "twins", sid, "osm_geom.json"), os.path.join(ROOT, "renders", sid)], check=True)
    print("imagery:", meta["out"], "(overview.jpg, raw.jpg, crop_*.jpg); %.3f m per pixel; centre pixel (%d, %d)" % (mpp, (xt - x0) * 256, (yt - y0) * 256))


def poly_area(P):
    return abs(sum(P[i][0] * P[i - 1][1] - P[i - 1][0] * P[i][1] for i in range(len(P)))) / 2


def in_poly(q, P):
    c = False
    for i in range(len(P)):
        (x1, z1), (x2, z2) = P[i - 1], P[i]
        if (z1 > q[1]) != (z2 > q[1]) and q[0] < (x2 - x1) * (q[1] - z1) / (z2 - z1) + x1:
            c = not c
    return c


def poly_dist(q, P):
    """Metres from point q to polygon P (0 inside)."""
    if in_poly(q, P):
        return 0.0
    best = 1e18
    for i in range(len(P)):
        (ax, az), (bx, bz) = P[i - 1], P[i]
        dx, dz = bx - ax, bz - az
        L = dx * dx + dz * dz
        t = 0 if L == 0 else max(0, min(1, ((q[0] - ax) * dx + (q[1] - az) * dz) / L))
        best = min(best, math.hypot(q[0] - ax - t * dx, q[1] - az - t * dz))
    return best


def poly_rects(P, cell=30.0):
    """Cover a polygon with axis-aligned rectangles: rasterise at `cell` metres, merge runs along each row."""
    def inside(x, z):
        c = False
        for i in range(len(P) - 1):
            (x1, z1), (x2, z2) = P[i], P[i + 1]
            if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / ((z2 - z1) or 1e-9) + x1:
                c = not c
        return c
    xs, zs = [p[0] for p in P], [p[1] for p in P]
    out = []
    z = min(zs)
    while z < max(zs):
        x, run = min(xs), None
        while x <= max(xs) + cell:
            if x <= max(xs) and inside(x + cell / 2, z + cell / 2):
                run = run if run is not None else x
            elif run is not None:
                out.append([round(run, 1), round(z, 1), round(x, 1), round(z + cell, 1)])
                run = None
            x += cell
        z += cell
    return out


def build(sid):
    from twinlib import Twin
    H = os.path.join(ROOT, "twins", sid)
    S = json.load(open(os.path.join(H, "site.json")))
    G = json.load(open(os.path.join(H, "osm_geom.json")))
    BH = S.get("height_m", 15.0)
    t = Twin(sid, S["title"], meta=dict(subtitle=S.get("subtitle", ""), config=S.get("config", []), params={k: v for k, v in S.items() if k in ("height_m", "turbine_mw")},
                                        flythrough=["site", "homes", "site"]))
    d = t.deftype
    E, C = "estimate", "confirmed"
    d("ground", "Ground", "site", (0.62, 0.66, 0.58), nopick=1)
    d("fence", "Campus edge", "site", (0.25, 0.27, 0.30), alpha=0.35, spec="from imagery", confidence=E)
    d("wall", "Data center building", "structure", (0.86, 0.87, 0.89), alpha=0.5, spec="footprint from OpenStreetMap; height %g m estimated" % BH, confidence=E)
    d("screen", "Other building or screening wall", "structure", (0.62, 0.64, 0.68), spec="height an estimate", confidence=E)
    d("home", "Home (OpenStreetMap)", "site", (0.85, 0.70, 0.45), spec="position from OpenStreetMap", confidence=C)
    d("gen", "Diesel generator set", "power", (0.88, 0.74, 0.16), spec=S.get("gen_spec", "count from records or imagery; positions estimated"), confidence=E)
    d("turbine", "Gas turbine package", "power", (0.90, 0.90, 0.92), spec=S.get("turbine_spec", "from records or imagery"), confidence=E)
    d("chiller", "Roof or yard cooling unit", "liquid", (0.30, 0.34, 0.38), spec=S.get("roof_spec", "count from imagery; type and rating estimated"), confidence=E)
    d("tower", "Cooling tower cell", "liquid", (0.55, 0.70, 0.80), spec="from imagery", confidence=E)
    d("xfmr", "Transformer or substation", "power", (0.42, 0.52, 0.44), spec="from imagery", confidence=E)
    d("road", "Road (OpenStreetMap)", "site", (0.40, 0.41, 0.43), nopick=1)
    d("wood", "Woodland (OpenStreetMap)", "site", (0.25, 0.50, 0.25), alpha=0.35, spec="treated as dense foliage, ISO 9613-2 Annex A", confidence=C)
    t.box0("ground", -800, -0.3, -800, 1600, 0.28, 1600)
    FX0, FZ0, FX1, FZ1 = S["fence"]
    for (x, z, sx, sz) in ((FX0, FZ0, FX1 - FX0, 0.06), (FX0, FZ1, FX1 - FX0, 0.06), (FX0, FZ0, 0.06, FZ1 - FZ0), (FX1, FZ0, 0.06, FZ1 - FZ0)):
        t.box0("fence", x, 0, z, sx, 2.0, sz)
    blds = S.get("buildings") or [dict(poly=G["buildings"][0]["poly"])]
    boxes = []
    for i, b in enumerate(blds):
        P = b.get("poly")
        x0, x1 = (min(p[0] for p in P), max(p[0] for p in P)) if P else (b["x0"], b["x1"])
        z0, z1 = (min(p[1] for p in P), max(p[1] for p in P)) if P else (b["z0"], b["z1"])
        h = b.get("h", BH)
        boxes.append((x0, x1, z0, z1, h))
        if i == 0:          # the noise study's main building
            for (x, z, sx, sz) in [(x0, z0, x1 - x0, 0.3), (x0, z1 - 0.3, x1 - x0, 0.3), (x0, z0, 0.3, z1 - z0), (x1 - 0.3, z0, 0.3, z1 - z0)]:
                t.box0("wall", x, 0, z, sx, h, sz)
            t.box0("wall", x0, h - 0.3, z0, x1 - x0, 0.3, z1 - z0)
        else:
            t.box0("screen", x0, 0, z0, x1 - x0, h, z1 - z0, group="Building %d" % (i + 1))
    LIM = max(780, max(max(abs(b[0]), abs(b[1]), abs(b[2]), abs(b[3])) for b in boxes) + 600)   # scene half-width: 600 m past the farthest building
    ru = S.get("roof_units", {}).get("count", 0)
    on = S.get("roof_units", {}).get("buildings", [0])
    group = max(1, math.ceil(ru / 120))      # many small units: model clusters of `group` units at the summed sound power
    ru_total, ru = ru, math.ceil(ru / group)
    ru_per = ru_total / ru if ru else 1      # units per drawn cluster, so the clusters' total sound power equals the fleet's exactly
    tot_a = sum((boxes[i][1] - boxes[i][0]) * (boxes[i][3] - boxes[i][2]) for i in on)
    k_ = 0
    for bi_n, bi in enumerate(on):
        x0, x1, z0, z1, h = boxes[bi]
        n_b = ru - k_ if bi_n == len(on) - 1 else round(ru * (x1 - x0) * (z1 - z0) / tot_a)
        if n_b <= 0:
            continue
        P = blds[bi].get("poly")
        fill = poly_area(P) / max(1.0, (x1 - x0) * (z1 - z0)) if P else 1.0
        spots = []
        if fill >= 0.9:          # near-rectangular roof: an even grid over the bounding box, as before
            rows = max(1, round(math.sqrt(n_b * (z1 - z0) / max(1, (x1 - x0)))))
            cols = math.ceil(n_b / rows)
            spots = [(x0 + (c + 0.5) * (x1 - x0) / cols, z0 + (r + 0.5) * (z1 - z0) / rows) for r, c in (divmod(n_, cols) for n_ in range(n_b))]
            if P and not all(in_poly(q, P) for q in spots):
                spots = []       # a corner of the grid falls off a nearly square roof: place them as for an L shape
        if not spots:            # L-shaped or slanted roof: a finer grid, keeping only points on the roof
            m = n_b / max(fill, 0.05)
            inside_ = []
            for _ in range(40):          # bounded: a degenerate outline keeps whatever roof points were found
                rows = max(1, round(math.sqrt(m * (z1 - z0) / max(1, (x1 - x0)))))
                cols = math.ceil(m / rows)
                grid = [(x0 + (c + 0.5) * (x1 - x0) / cols, z0 + (r + 0.5) * (z1 - z0) / rows) for r in range(rows) for c in range(cols)]
                inside_ = [q for q in grid if in_poly(q, P)] or inside_
                if len(inside_) >= n_b:
                    break
                m *= 1.2
            spots = inside_ or [((x0 + x1) / 2, (z0 + z1) / 2)]    # several units may share a spot; never off the roof
            spots = [spots[int(i * len(spots) / n_b)] for i in range(n_b)]
        for n_, (sx, sz) in enumerate(spots):
            t.box0("chiller", sx - 1.3, h, sz - 1.3, 2.6, 2.6, 2.6, group="Roof unit %d" % (k_ + n_ + 1))
        k_ += n_b
    gtotal = sum(g["count"] for g in S.get("gens", []))
    ggroup = max(1, math.ceil(gtotal / 40))           # large fleets: clusters of `ggroup` sets at the summed sound power
    gparts = [max(1, round(g["count"] / ggroup)) if g["count"] else 0 for g in S.get("gens", [])]
    gper = gtotal / sum(gparts) if sum(gparts) else 1  # sets per drawn cluster: total sound power equals the fleet's exactly, not rounded up per row
    for g, gn in zip(S.get("gens", []), gparts):
        g = dict(g, count=gn)
        if "building" in g:          # a row along one side of a building, set off by `offset` metres
            x0, x1, z0, z1, _ = boxes[g["building"]]
            o = g.get("offset", 8)
            g = dict(g, **{"n": dict(x0=x0, x1=x1, z0=z1 + o, z1=z1 + o), "s": dict(x0=x0, x1=x1, z0=z0 - o, z1=z0 - o),
                           "e": dict(x0=x1 + o, x1=x1 + o, z0=z0, z1=z1), "w": dict(x0=x0 - o, x1=x0 - o, z0=z0, z1=z1)}[g["side"]])
        n_ = g["count"]
        horiz = (g["x1"] - g["x0"]) >= (g["z1"] - g["z0"])
        for i in range(n_):
            f = (i + 0.5) / n_
            x = g["x0"] + f * (g["x1"] - g["x0"]) if horiz else (g["x0"] + g["x1"]) / 2
            z = (g["z0"] + g["z1"]) / 2 if horiz else g["z0"] + f * (g["z1"] - g["z0"])
            t.box0("gen", x - 1.5, 0, z - 1.5, 3.0 if horiz else 12.0, 3.5, 12.0 if horiz else 3.0, group=g.get("label", "Generator row") + " %d" % (i + 1))
    for i, p in enumerate(S.get("turbines", [])):
        t.box0("turbine", p["x"] - 3, 0, p["z"] - 10, 6, 4.5, 20, group="Gas turbine %d" % (i + 1))
    for i, p in enumerate(S.get("cooling_towers", [])):
        t.box0("tower", p["x"] - 4, 0, p["z"] - 4, 8, 6, 8, group="Cooling tower cell %d" % (i + 1))
    for i, p in enumerate(S.get("transformers", [])):
        t.box0("xfmr", p["x"] - 2, 0, p["z"] - 2, 4, 3, 4, group="Transformer %d" % (i + 1))
    for w in S.get("screens", []):
        t.box0("screen", w["x0"], 0, w["z0"], max(1.0, w["x1"] - w["x0"]), w.get("h", 6.0), max(1.0, w["z1"] - w["z0"]), group="Screening wall")
    for r in G.get("roads", []):
        w = {"motorway": 22, "trunk": 18, "primary": 14, "secondary": 11, "tertiary": 9}.get(r["kind"], 6)
        for (ax, az), (bx, bz) in zip(r["pts"], r["pts"][1:]):
            L = math.hypot(bx - ax, bz - az)
            if L > 0.5 and max(abs(ax), abs(az)) < 790:
                t.box("road", (ax + bx) / 2, 0.02, (az + bz) / 2, L, 0.04, w, rot=-math.degrees(math.atan2(bz - az, bx - ax)))
    woods = []
    for w in G.get("woods", []):
        for rr in poly_rects(w["pts"]):
            if max(abs(rr[0]), abs(rr[1]), abs(rr[2]), abs(rr[3])) < LIM + 20:
                woods.append(rr)
                t.box0("wood", rr[0], 0, rr[1], rr[2] - rr[0], 15, rr[3] - rr[1])
    struct_h = S.get("structure_height_m", 8.0)
    for i, b in enumerate(G.get("structures", [])):
        P = b["poly"]
        h = float(b["height"]) if b.get("height") else (float(b["levels"]) * 4 if b.get("levels") else struct_h)
        t.box0("screen", min(p[0] for p in P), 0, min(p[1] for p in P), max(p[0] for p in P) - min(p[0] for p in P), h,
               max(p[1] for p in P) - min(p[1] for p in P), group="Other building (%s, %d m2, %s m tall%s)" % (b["tag"], b["area"], round(h), "" if b.get("height") or b.get("levels") else ", height assumed"))
    def bld_dist(hx, hz):     # distance to the nearest modelled building wall (the OSM fetch measured to any large building)
        return round(min(poly_dist((hx, hz), b.get("poly")) if b.get("poly") else
                         math.hypot(max(bx[0] - hx, 0, hx - bx[1]), max(bx[2] - hz, 0, hz - bx[3])) for b, bx in zip(blds, boxes)))
    G["homes"] = [[bld_dist(hx, hz), kind, hx, hz] for _, kind, hx, hz in G["homes"]]
    for hx, hz in S.get("extra_homes", []):     # homes visible in the imagery but missing from OpenStreetMap
        G["homes"].append([bld_dist(hx, hz), "home seen in imagery, not in OpenStreetMap", hx, hz])
    G["homes"].sort()
    for k, (dist, kind, hx, hz) in enumerate(G["homes"]):
        if abs(hx) < LIM and abs(hz) < LIM:
            t.box0("home", hx - 5, 0, hz - 5, 10, 7, 10, group="Home %d (%s, %d m from the data center)" % (k + 1, kind, dist))
    cx, cz = (FX0 + FX1) / 2, (FZ0 + FZ1) / 2
    t.camera("site", (cx + 420, 320, cz - 380), (cx, 0, cz), "Whole site and neighbours")
    h0 = G["homes"][0] if G["homes"] else (0, "", cx, FZ1 + 200)
    t.camera("homes", (h0[2] + (h0[2] - cx) * 0.4, 40, h0[3] + (h0[3] - cz) * 0.4), (cx, 8, cz), "From the nearest homes")
    t.camera("plan", (cx, 900, cz), (cx, 0, cz + 1), "Plan view")
    t.write_all(os.path.join(H, "out"))
    c = t.counts()
    has_turb = bool(S.get("turbines"))
    span_x = max(b[1] for b in boxes) - min(b[0] for b in boxes) + 1200    # grid extent: buildings plus the 600 m pad
    span_z = max(b[3] for b in boxes) - min(b[2] for b in boxes) + 1200
    noise = dict(
        keys=dict(gen=["gen"], mgen=[], chiller=["chiller", "tower"], xfmr=["xfmr"], wall=["wall"], fence=["fence"]),
        turbine_key="turbine" if has_turb else None, screen_key="screen", homes_key="home", height_offset={"chiller": BH},
        real_site=True, pad=600.0, cell=max(14.0, float(round(math.sqrt(span_x * span_z / 10000)))),   # about 10,000 grid cells; homes are exact
        diesel_desc="All %d diesel sets running (a utility or turbine outage), plus cooling units." % c.get("gen", 0),
        gas_recip=dict(units=0, running=0, mw=3.3), gas_turbine=dict(units=len(S.get("turbines", [])), running=len(S.get("turbines", [])), mw=S.get("turbine_mw") or 6),
        mode_labels={
            "grid": {"label": "Normal operation: cooling units" + (" (turbines off)" if has_turb else ""), "desc": "Cooling units and transformers running; generators off."},
            "outage": {"label": "Outage: all diesel generators", "desc": "All diesel sets running, plus cooling units."},
            "test": {"label": "Test of one diesel generator"},
            "gas_recip": {"label": "Not used at this site"},
            "gas_turbine": {"label": "On-site gas turbines running" if has_turb else "Not used at this site", "desc": "All turbines running, plus cooling units."},
        },
        site_note=" ".join(S["notes"]) if isinstance(S.get("notes"), list) else S.get("notes", "A real site modelled from outside; sound levels are estimates."),
        rotation_deg=G.get("rotation_deg", 0.0), kind_overrides=S.get("kind_overrides", {}),
        roof_group=round(ru_per, 4), gen_group=round(gper, 4), woods_rects=woods,   # units or sets per drawn cluster
        roads=[dict(kind=r["kind"], pts=r["pts"]) for r in G.get("roads", []) if r["kind"] in ("motorway", "trunk", "primary", "secondary", "tertiary", "residential", "unclassified")],
        woods=[w["pts"] for w in G.get("woods", [])],
        config=S.get("config", []), default_mode=S.get("default_mode"), modes=S.get("modes"), mitigations=S.get("mitigations"), default_limit=S.get("default_limit"), ordinance=S.get("ordinance"),
    )
    if ggroup > 1:
        baseg = json.load(open(os.path.join(ROOT, "data", "noise_sources.json")))["diesel"]
        ovg = noise["kind_overrides"].setdefault("diesel", {})
        g10 = 10 * math.log10(gper)
        ovg["std"] = round(ovg.get("std", baseg["std"]) + g10, 1)
        ovg["quiet"] = round(ovg.get("quiet", baseg["quiet"]) + g10, 1)
        ovg["basis"] = (ovg.get("basis", "") + " Modelled as %d clusters of %.2f sets on average (+%.1f dB each), %d sets in all." % (sum(gparts), gper, g10, gtotal)).strip()
    if group > 1:
        base = json.load(open(os.path.join(ROOT, "data", "noise_sources.json")))["chiller"]
        ov = noise["kind_overrides"].setdefault("chiller", {})
        g10 = 10 * math.log10(ru_per)
        ov["std"] = round(ov.get("std", base["std"]) + g10, 1)
        ov["quiet"] = round(ov.get("quiet", base["quiet"]) + g10, 1)
        ov["basis"] = (ov.get("basis", "") + " Modelled as %d clusters of %.2f units on average (+%.1f dB each), %d units in all." % (ru, ru_per, g10, ru_total)).strip()
    for k, v in S.get("mode_labels", {}).items():
        noise["mode_labels"].setdefault(k, {}).update(v)
    if not has_turb:
        noise.pop("turbine_key")
    json.dump(noise, open(os.path.join(H, "noise.json"), "w"), indent=1)
    print("built %s: %s" % (sid, {k: c.get(k, 0) for k in ("wall", "screen", "chiller", "tower", "gen", "turbine", "xfmr", "home")}))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "fetch":
        fetch(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else 420)
    elif cmd == "build":
        build(sys.argv[2])
