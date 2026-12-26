#!/usr/bin/env python3
"""Fill a real site's geometry from Microsoft's Global ML Building Footprints where OpenStreetMap has few buildings.

    python3 -I tools/realsite_msbf.py <id> <footprints.csv.gz>

Run isolated: the footprint file is downloaded data. Reads twins/<id>/osm_geom.json (roads and woodland from
OpenStreetMap, in the site's local frame) and replaces buildings and homes with footprints within 1.1 km:
footprints over 4,000 m2 within 600 m are the data center candidates (with the dataset's estimated height), 50 to
450 m2 are probable homes, 1,500 to 4,000 m2 are other large buildings. The frame is turned so the largest nearby
building is square, as in tools/realsite.py. Source: Microsoft Global ML Building Footprints, release 2026-02-03
(ODbL); heights are machine-learned estimates.
"""
import gzip
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sid, gz = sys.argv[1], sys.argv[2]
path = os.path.join(ROOT, "twins", sid, "osm_geom.json")
G = json.load(open(path))
lat0, lon0 = G["lat"], G["lon"]
mx = lambda lon: (lon - lon0) * 111320 * math.cos(math.radians(lat0))
my = lambda lat: (lat - lat0) * 110540
area = lambda P: 0.5 * abs(sum(P[i][0] * P[i + 1][1] - P[i + 1][0] * P[i][1] for i in range(len(P) - 1)))

feats = []
with gzip.open(gz, "rt") as f:
    for line in f:
        if not line.startswith("{"):
            continue
        d = json.loads(line)
        ring = d["geometry"]["coordinates"][0]
        lo, la = ring[0]
        if abs(la - lat0) > 0.011 or abs(lo - lon0) > 0.014:
            continue
        P = [(round(mx(x), 1), round(my(y), 1)) for x, y in ring]
        cx, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
        if math.hypot(cx, cz) > 1100:
            continue
        h = d["properties"].get("height")
        feats.append(dict(poly=P, area=round(area(P)), cx=round(cx), cz=round(cz), h=round(h, 1) if h and h > 0 else None))

big = sorted([b for b in feats if b["area"] > 4000 and math.hypot(b["cx"], b["cz"]) < 600], key=lambda b: -b["area"])[:8]
rot = 0.0
if big:
    P = big[0]["poly"]
    e = max(range(len(P) - 1), key=lambda i: math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]))
    ang = math.degrees(math.atan2(P[e + 1][1] - P[e][1], P[e + 1][0] - P[e][0])) % 90
    rot = ang if ang <= 45 else ang - 90
    rot = 0.0 if abs(rot) < 4 else rot
old = math.radians(G.get("rotation_deg", 0.0))
c0, s0 = math.cos(old), math.sin(old)                       # undo the old turn of roads and woodland
c, s = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))
undo = lambda x, z: (x * c0 - z * s0, x * s0 + z * c0)
R = lambda x, z: (round(x * c - z * s, 1), round(x * s + z * c, 1))
for b in feats:
    b["poly_geo"] = b["poly"]
    b["poly"] = [R(*p) for p in b["poly"]]


def segd(px, py, a, b):
    (x1, y1), (x2, y2) = a, b
    dx, dy = x2 - x1, y2 - y1
    t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)


homes = []
for b in feats:
    if 50 <= b["area"] <= 450:
        x, z = sum(p[0] for p in b["poly"]) / len(b["poly"]), sum(p[1] for p in b["poly"]) / len(b["poly"])
        d = min(min(segd(x, z, B["poly"][i], B["poly"][i + 1]) for i in range(len(B["poly"]) - 1)) for B in big) if big else math.hypot(x, z)
        if d > 30:
            homes.append((round(d), "probable home (Microsoft footprint)", round(x), round(z)))
homes.sort()
structures = [dict(name="", tag="footprint", area=b["area"], poly=b["poly"], levels=None, height=b["h"]) for b in feats
              if 1500 <= b["area"] <= 4000 and math.hypot(b["cx"], b["cz"]) < 650]
G["buildings"] = [dict(name="Footprint %d" % (i + 1), tag="footprint", area=b["area"], poly=b["poly"], poly_geo=b["poly_geo"], cx=b["cx"], cz=b["cz"], height=b["h"]) for i, b in enumerate(big)]
G["homes"] = homes
G["structures"] = structures
G["roads"] = [dict(r, pts=[R(*undo(*p)) for p in r["pts"]]) for r in G.get("roads", [])]
G["woods"] = [dict(w, pts=[R(*undo(*p)) for p in w["pts"]]) for w in G.get("woods", [])]
G["rotation_deg"] = round(rot, 1)
G["footprint_source"] = "Microsoft Global ML Building Footprints, release 2026-02-03 (ODbL); heights are machine-learned estimates"
json.dump(G, open(path, "w"))
print("%s: %d footprints within 1.1 km; %d large buildings %s; %d probable homes (nearest %s m); %d other large buildings; turned %.1f degrees" % (
    sid, len(feats), len(big), [(b["area"], b["h"], b["cx"], b["cz"]) for b in big], len(homes), [h[0] for h in homes[:6]], len(structures), rot))
