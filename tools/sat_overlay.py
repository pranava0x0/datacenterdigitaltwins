#!/usr/bin/env python3
"""Write data/sat-overlay.js: per real-site twin, the noise map's local frame (lat/lon origin and turn,
from twins/<id>/osm_geom.json) and the dated Sentinel-2 frames already in data/site-records.json, so
viz/noise.html can draw the imagery under the noise map. No downloads; derived from files in the repo."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
recs = json.loads((ROOT / 'data/site-records.json').read_text())['sites']
out = {}
for tid, s in sorted(recs.items()):
    g, im = ROOT / 'twins' / tid / 'osm_geom.json', s.get('imagery') or {}
    if not g.exists() or not im.get('frames'):
        continue
    G = json.loads(g.read_text())
    out[tid] = dict(lat=G['lat'], lon=G['lon'], rot=G.get('rotation_deg', 0.0), bbox=im['bbox_wgs84'],
                    res_m=im.get('resolution_m'), attribution=im.get('attribution', ''),
                    frames=[dict(date=f['acquired'][:10], image=f['image']) for f in im['frames'] if f.get('image')])
(ROOT / 'data/sat-overlay.js').write_text('window.SAT = ' + json.dumps(out, separators=(',', ':')) + ';\n')
print(len(out), 'sites:', ', '.join(out))
