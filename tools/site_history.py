#!/usr/bin/env python3
"""Acquire dated Sentinel-2 context images; frozen manifests make refreshes explicit.

  python tools/site_history.py discover all --years 2019 2022 2024 2026
  python tools/site_history.py render all

Requires rasterio and Pillow (see docs/site-records.md). Discover uses the public
Earth Search API; render reuses the selected item, assets and common crop exactly.
These 10 m images are construction context, never equipment/commissioning proof.
"""
import argparse
from datetime import date
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
API = "https://earth-search.aws.element84.com/v1"


def read(url):
    with urlopen(url, timeout=60) as response:
        return json.load(response)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def sites(which):
    rows = json.loads((ROOT / "twins/catalog.json").read_text())
    return [r['id'] for r in rows if r['kind'] == 'real-site' and r['published']
            and (which == 'all' or r['id'] == which)]


def crop(asset, projection, bounds, size, categorical=False):
    import rasterio
    from rasterio.vrt import WarpedVRT
    from rasterio.transform import from_bounds
    from rasterio.enums import Resampling
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='60'):
        with rasterio.open(asset) as src:
            with WarpedVRT(src, crs=projection, transform=from_bounds(*bounds, size, size),
                           width=size, height=size, resampling=Resampling.nearest if categorical else Resampling.bilinear) as vrt:
                return vrt.read(), vrt.dataset_mask()


def discover(tid, years, as_of):
    from rasterio.warp import transform, transform_bounds
    import numpy as np
    g = json.loads((ROOT / 'twins' / tid / 'osm_geom.json').read_text())
    sitefile = ROOT / 'twins' / tid / 'site.json'
    site = json.loads(sitefile.read_text()) if sitefile.exists() else {}
    lon, lat = g['lon'], g['lat']
    projection = f'EPSG:{32600 + int((lon + 180) / 6) + 1}'
    x, y = transform('EPSG:4326', projection, [lon], [lat])
    # Circular radius contains rotated model fence corners as well as nearby homes.
    f = site.get('fence', [-650, -650, 650, 650])
    radius = max(1000, math.ceil((max(math.hypot(a, b) for a in (f[0], f[2]) for b in (f[1], f[3])) + 300) / 10) * 10)
    bounds = [x[0]-radius, y[0]-radius, x[0]+radius, y[0]+radius]
    bbox = transform_bounds(projection, 'EPSG:4326', *bounds)
    manifest = dict(schema_version=1, twin=tid, retrieved=as_of, crs=projection,
                    bounds_m=bounds, bbox_wgs84=bbox, size_px=int(radius/5), resolution_m=10,
                    attribution='Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.',
                    selection='May–September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.',
                    frames=[], gaps=[])
    for year in years:
        if f'{year}-09-30' > as_of:
            raise ValueError('Select completed May–September windows before the as-of date')
        query = dict(collections='sentinel-2-l2a', bbox=','.join(map(str,bbox)),
                     datetime=f'{year}-05-01T00:00:00Z/{year}-09-30T23:59:59Z', limit=100)
        url = API + '/search?' + urlencode(query)
        candidates = []
        while url:
            page = read(url)
            candidates.extend(page['features'])
            url = next((l['href'] for l in page['links'] if l['rel']=='next'), None)
        candidates.sort(key=lambda f: (f['properties'].get('eo:cloud_cover',100),
                                       -int(f['properties']['datetime'][:10].replace('-','')), f['id']))
        selected = None
        for item in candidates[:20]:
            assets = item['assets']
            if not all(k in assets for k in ('visual','scl')):
                continue
            scl, mask = crop(assets['scl']['href'], projection, bounds, int(radius/10), True)
            bad = float(np.mean(np.isin(scl[0], [0,1,3,8,9,10,11]) | (mask == 0)))
            if bad > .03:
                continue
            selected = dict(item_id=item['id'], acquired=item['properties']['datetime'],
                            item_url=API + '/collections/sentinel-2-l2a/items/' + item['id'],
                            visual_url=assets['visual']['href'], scl_url=assets['scl']['href'],
                            tile_cloud_percent=item['properties'].get('eo:cloud_cover'),
                            crop_obscured_percent=round(bad*100,3), review='unreviewed')
            folder = ROOT / 'research/site-history' / tid
            write(folder / (item['id']+'.json'), item)
            manifest['frames'].append(selected)
            print(tid, year, selected['acquired'], 'obscured %', selected['crop_obscured_percent'], flush=True)
            break
        if not selected:
            manifest['gaps'].append(f'{year}: no acceptable crop among the 20 lowest-cloud candidates ({len(candidates)} found).')
    write(ROOT / 'research/site-history' / tid / 'manifest.json', manifest)


def render(tid):
    import numpy as np
    from PIL import Image
    import PIL
    import rasterio
    import platform
    path = ROOT / 'research/site-history' / tid / 'manifest.json'
    m = json.loads(path.read_text())
    m['render_environment'] = dict(python=platform.python_version(), rasterio=rasterio.__version__,
                                  gdal=rasterio.__gdal_version__, pillow=PIL.__version__,
                                  resampling='bilinear RGB; nearest SCL', jpeg_quality=90, jpeg_subsampling=0)
    for frame in m['frames']:
        rgb, mask = crop(frame['visual_url'], m['crs'], m['bounds_m'], m['size_px'])
        if np.mean(mask == 0) > .03:
            raise ValueError(f'{tid}: RGB crop missing >3% pixels')
        rel = f'data/imagery/{tid}/{frame["acquired"][:10]}.jpg'
        dst = ROOT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(rgb[:3].transpose(1,2,0)).save(dst, quality=90, subsampling=0)
        frame['image'] = rel
        frame['sha256'] = hashlib.sha256(dst.read_bytes()).hexdigest()
    write(path, m)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['discover', 'render'])
    p.add_argument('twin')
    p.add_argument('--years', nargs='+', type=int, default=[2019,2022,2024,2026])
    p.add_argument('--as-of', default=date.today().isoformat(), help='Retrieval date, YYYY-MM-DD')
    args = p.parse_args()
    date.fromisoformat(args.as_of)
    ids = sites(args.twin)
    if not ids:
        p.error('no published real site matched')
    for tid in ids:
        if args.command == 'discover':
            discover(tid, args.years, args.as_of)
        else:
            render(tid)
