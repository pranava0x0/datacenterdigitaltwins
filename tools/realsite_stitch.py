"""Stitch downloaded imagery tiles and draw the OpenStreetMap outlines on them. Run isolated (python3 -I): the tiles are
downloaded data. Pillow is loaded from the user site-packages explicitly because -I drops it from the path.

    python3 -I tools/realsite_stitch.py <meta.json> <osm_geom.json> <renders dir>
"""
import json
import os
import site
import sys

sys.path.append(site.getusersitepackages())
from PIL import Image, ImageDraw  # noqa: E402

meta, geom, rdir = sys.argv[1], sys.argv[2], sys.argv[3]
M, G = json.load(open(meta)), json.load(open(geom))
k, z, x0, y0, mpp = M["k"], M["z"], M["x0"], M["y0"], M["mpp"]
im = Image.new("RGB", (k * 256, k * 256))
for i in range(k):
    for j in range(k):
        f = os.path.join(M["tiles"], "%d_%d_%d.jpg" % (z, x0 + i, y0 + j))
        if os.path.exists(f) and os.path.getsize(f) > 500:
            im.paste(Image.open(f).convert("RGB"), (i * 256, j * 256))
im.save(os.path.join(M["out"], "raw.jpg"), quality=90)
cx, cy = (M["xt"] - x0) * 256, (M["yt"] - y0) * 256
P = lambda x, z_: (cx + x / mpp, cy - z_ / mpp)
ov = im.copy()
d = ImageDraw.Draw(ov)
for b in G["buildings"]:
    pts = [P(*p) for p in b.get("poly_geo", b["poly"])]
    d.line(pts + [pts[0]], fill=(255, 0, 0), width=3)
import math
r = math.radians(G.get("rotation_deg", 0.0))
for h in G["homes"][:40]:
    x, y = P(h[2] * math.cos(r) - h[3] * math.sin(r), h[2] * math.sin(r) + h[3] * math.cos(r))
    d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(0, 255, 255), width=3)
for m in (100, 200, 300, 400):          # 100 m grid ticks from the point, for reading positions off the image
    for s in (-1, 1):
        x, y = P(s * m, 0)
        d.text((x - 12, y + 4), "%+d m E" % (s * m), fill=(255, 255, 0))
        x, y = P(0, s * m)
        d.text((x + 4, y - 6), "%+d m N" % (s * m), fill=(255, 255, 0))
d.line([P(-400, 0), P(400, 0)], fill=(255, 255, 0), width=1)
d.line([P(0, -400), P(0, 400)], fill=(255, 255, 0), width=1)
ov.resize((1100, 1100)).save(os.path.join(M["out"], "overview.jpg"), quality=85)
os.makedirs(rdir, exist_ok=True)
ov.resize((1400, 1400)).save(os.path.join(rdir, "satellite-annotated.png"))
# four quadrant crops at full resolution, around the point, for counting equipment
half = k * 128
for name, (ox, oy) in dict(nw=(-1, -1), ne=(0, -1), sw=(-1, 0), se=(0, 0)).items():
    box = (int(cx + ox * 600), int(cy + oy * 600), int(cx + (ox + 1) * 600), int(cy + (oy + 1) * 600))
    im.crop(box).save(os.path.join(M["out"], "crop_%s.jpg" % name), quality=88)
print("stitched", im.size)
