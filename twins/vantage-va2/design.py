#!/usr/bin/env python3
"""Twin #4: Vantage Data Centers VA2, 22318 / 22435 Glenn Drive, Sterling, Loudoun County, VA. Estimated from public data.

A real, operating site, modelled from outside: no design documents. Sources, in order of weight:
  - VA DEQ air permit Registration No. 74242, as summarised in the Piedmont Environmental Council report (Feb 2026,
    pecva.org): eight natural-gas simple-cycle turbines (TG-01 to TG-08), 51 diesel generator sets (49 emergency,
    2 black-start), turbine stack 2.74 m inside diameter, representative stack height 15.24 m. (confirmed in that report)
  - Esri World Imagery at about 0.23 m per pixel (read 2026-11-16): building outline, about 78 roof units, generator
    enclosures in walled bays on the west and east sides, the walled turbine yard to the south-east with 8 packages
    and their round stacks, a switchgear pad east of the turbines. (estimate from imagery)
  - OpenStreetMap: building footprint "Vantage VA2" (about 17,300 m2) and the homes around it (osm_geom.json).
  - Turbine rating 16.5 MW each (132 MW) is from one secondary source; unconfirmed.
Estimated: building height (about 18 m, from the shadow), what the roof units are (air-cooled chillers or condensers),
generator positions within the bays, wall heights, and every sound level.

Local coordinates: metres east (x) and north (z) of 38.99787 N, 77.43018 W. The building is drawn axis-aligned.

Run:  python3 twins/vantage-va2/design.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from twinlib import Twin  # noqa: E402

G = json.load(open(os.path.join(HERE, "osm_geom.json")))
BX0, BX1, BZ0, BZ1, BH = -80.0, 72.0, -62.0, 78.0, 18.0       # building, axis-aligned approximation of the OSM outline
FX0, FX1, FZ0, FZ1 = -125.0, 215.0, -150.0, 112.0             # campus edge (perimeter road), from imagery
P = dict(turbines=8, turbine_mw=16.5, diesel_sets=51, roof_units=78, building_height_m=BH)

t = Twin("vantage-va2", "Vantage VA2, Sterling VA (estimated from satellite imagery and the air permit)", meta=dict(
    subtitle="A real site modelled from outside: 8 gas turbines (about 132 MW, running as the main power supply), 51 diesel generators "
             "and about 78 roof units, with the homes around it from OpenStreetMap. Positions from satellite imagery; sound levels estimated.",
    params=P, flythrough=["site", "homes", "turbines", "roof", "site"]))
C, R, E = "confirmed", "reported", "estimate"
d = t.deftype
d("ground", "Ground", "site", (0.62, 0.66, 0.58), nopick=1)
d("road", "Road", "site", (0.45, 0.46, 0.47), nopick=1)
d("fence", "Campus edge", "site", (0.25, 0.27, 0.30), alpha=0.35, spec="from imagery", confidence=E)
d("wall", "Data center building (Vantage VA2)", "structure", (0.86, 0.87, 0.89), alpha=0.5,
  spec="about 17,300 m2 footprint (OpenStreetMap); about 18 m tall, estimated from its shadow", confidence=E)
d("screen", "Screening wall", "structure", (0.55, 0.58, 0.62), spec="height an estimate (6 m); walls reported upgraded with sound panels in 2026", confidence=E)
d("home", "Home (OpenStreetMap)", "site", (0.85, 0.70, 0.45), spec="footprint position from OpenStreetMap; drawn as a 10 m house", confidence=C)
d("turbine", "Natural-gas simple-cycle turbine package", "power", (0.90, 0.90, 0.92),
  spec="8 (TG-01 to TG-08, DEQ permit 74242, confirmed); about 16.5 MW each (reported); main power source, not backup", unit_kw=16500, confidence=C)
d("stack", "Turbine exhaust stack, 2.74 m diameter", "power", (0.55, 0.55, 0.58), shape="cyl", spec="about 15 m tall (PEC report, from public records)", confidence=R)
d("gen", "Diesel generator set", "power", (0.88, 0.74, 0.16), spec="51 in the model, unresolved: the DEQ assessment of the 2023 permit describes 40 emergency and 2 black-start sets; positions in the bays estimated", confidence=E)
d("chiller", "Roof unit (air-cooled chiller or condenser)", "liquid", (0.30, 0.34, 0.38), spec="about 78 counted on imagery; type and rating estimated", confidence=E)
d("xfmr", "Switchgear and transformer pad", "power", (0.42, 0.52, 0.44), spec="from imagery", confidence=E)

t.box0("ground", -700, -0.3, -700, 1400, 0.28, 1400)
for (x, z, sx, sz) in ((FX0, FZ0, FX1 - FX0, 0.06), (FX0, FZ1, FX1 - FX0, 0.06), (FX0, FZ0, 0.06, FZ1 - FZ0), (FX1, FZ0, 0.06, FZ1 - FZ0)):
    t.box0("fence", x, 0, z, sx, 2.0, sz)
t.box0("road", -700, -0.02, 118, 1400, 0.03, 14)            # road along the north side, between campus and homes
for (x, z, sx, sz) in [(BX0, BZ0, BX1 - BX0, 0.3), (BX0, BZ1 - 0.3, BX1 - BX0, 0.3), (BX0, BZ0, 0.3, BZ1 - BZ0), (BX1 - 0.3, BZ0, 0.3, BZ1 - BZ0)]:
    t.box0("wall", x, 0, z, sx, BH, sz)
t.box0("wall", BX0, BH - 0.3, BZ0, BX1 - BX0, 0.3, BZ1 - BZ0)
# roof units: 6 rows of 13
n = 0
for r in range(6):
    for c in range(13):
        if n >= P["roof_units"]:
            break
        t.box0("chiller", BX0 + 10 + c * 10.5, BH, BZ0 + 10 + r * 20.5, 2.6, 2.6, 12.0, group="Roof unit %d" % (n + 1))
        n += 1
# diesel generators in walled bays west and east of the building
for i in range(25):
    t.box0("gen", BX0 - 18, 0, BZ0 + 8 + i * 4.8, 12.0, 3.5, 3.2, group="Diesel generator W%d" % (i + 1))
for i in range(26):
    t.box0("gen", BX1 + 6, 0, BZ0 + 30 + i * 3.9, 12.0, 3.5, 3.0, group="Diesel generator E%d" % (i + 1))
for x0, x1 in ((BX0 - 21, BX0 - 20), (BX1 + 19, BX1 + 20)):
    t.box0("screen", x0, 0, BZ0, 1.0, 6.0, BZ1 - BZ0)
# turbine yard south-east, walled
TX = [52, 66, 82, 96, 111, 126, 141, 156]
for i, x in enumerate(TX):
    g = "Gas turbine TG-%02d" % (i + 1)
    t.box0("turbine", x - 3, 0, -120, 6.0, 4.5, 20.0, group=g)
    t.cyl("stack", x, 7.6, -97, 2.9, 15.2, group=g)
for (x, z, sx, sz) in ((20, -128, 175, 1.0), (20, -70, 175, 1.0), (20, -128, 1.0, 58), (194, -128, 1.0, 58)):
    t.box0("screen", x, 0, z, sx, 6.0, sz)
for i in range(3):
    t.box0("xfmr", 200 + i * 6, 0, -115, 4.0, 3.0, 4.0, group="Switchgear pad")
# homes from OpenStreetMap (within about 700 m)
for k, (dist, kind, hx, hz) in enumerate(G["homes"]):
    if abs(hx) < 690 and abs(hz) < 690:
        t.box0("home", hx - 5, 0, hz - 5, 10, 7, 10, group="Home %d (%s, %d m from the building)" % (k + 1, kind, dist))

t.camera("site", (420, 320, -380), (40, 0, 0), "Whole campus and neighbours")
t.camera("homes", (-40, 40, 330), (0, 8, 40), "From the homes to the north")
t.camera("turbines", (130, 45, -260), (105, 4, -100), "Turbine yard")
t.camera("roof", (-160, 90, -40), (0, 18, 10), "Roof units")
t.camera("plan", (40, 900, 0), (40, 0, 1), "Plan view")
t.meta["config"] = json.load(open(os.path.join(HERE, "noise.json")))["config"]     # the known-and-assumed table the viewer shows
power_path = os.path.join(ROOT, "data", "loadflow-vantage-va2.json")
if os.path.exists(power_path):
    t.meta["power"] = json.load(open(power_path))
stats = t.write_all(os.path.join(HERE, "out"))
c = t.counts()
print("wrote twin:", stats, "| turbines:", c["turbine"], "| diesel sets:", c["gen"], "| roof units:", c["chiller"], "| homes:", c["home"])
