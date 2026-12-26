#!/usr/bin/env python3
"""Validate authored site dossiers and publish them with frozen imagery metadata.

Run after editing research/site-records/*.json or imagery manifests. --check
detects stale public data without rewriting it. No network or model rebuild.
"""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
CATEGORIES = ('zoning', 'air', 'water', 'power', 'compliance')


def valid_date(value):
    date.fromisoformat(value)


def validate(record, tid):
    if record['twin'] != tid or record['schema_version'] != 1:
        raise ValueError(f'{tid}: incorrect identity/schema')
    valid_date(record['reviewed'])
    if set(record['gaps']) != set(CATEGORIES) or not all(record['gaps'].values()):
        raise ValueError(f'{tid}: every record category needs a coverage limitation')
    ids = set()
    for r in record['records']:
        if r['id'] in ids or r['category'] not in CATEGORIES:
            raise ValueError(f'{tid}: duplicate record or invalid category')
        ids.add(r['id'])
        for key in ('title','authority','status','scope','summary','model_use','locator'):
            if not r[key]:
                raise ValueError(f'{tid}/{r["id"]}: missing {key}')
        if r['evidence'] not in ('primary-reviewed','prior-review','reported-lead'):
            raise ValueError(f'{tid}: invalid evidence type')
        if urlparse(r['url']).scheme != 'https' or not urlparse(r['url']).netloc:
            raise ValueError(f'{tid}: invalid source URL')
        valid_date(r['accessed'])
        if r['document_date'] is not None:
            valid_date(r['document_date'])
    return record


def bundle(root=ROOT):
    catalog = json.loads((root/'twins/catalog.json').read_text())
    result = dict(schema_version=1, categories=list(CATEGORIES), sites={})
    for row in catalog:
        if not row['published'] or row['kind'] != 'real-site':
            continue
        tid = row['id']
        record = validate(json.loads((root/'research/site-records'/f'{tid}.json').read_text()), tid)
        manifest = root/'research/site-history'/tid/'manifest.json'
        record['imagery'] = json.loads(manifest.read_text()) if manifest.exists() else None
        if record['imagery']:
            m = record['imagery']
            if m['twin'] != tid:
                raise ValueError(f'{tid}: imagery identity mismatch')
            dates = set()
            for frame in m['frames']:
                valid_date(frame['acquired'][:10])
                if frame['acquired'] in dates or frame['acquired'][:10] > m['retrieved']:
                    raise ValueError(f'{tid}: duplicate/future acquisition date')
                dates.add(frame['acquired'])
                asset = (root/frame['image']).resolve()
                if not asset.is_relative_to((root/'data/imagery'/tid).resolve()):
                    raise ValueError(f'{tid}: invalid image path')
                if hashlib.sha256(asset.read_bytes()).hexdigest() != frame['sha256']:
                    raise ValueError(f'{tid}: image hash mismatch')
                if frame['review'] != 'context-reviewed':
                    raise ValueError(f'{tid}: image needs visual review')
        result['sites'][tid] = record
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    output = json.dumps(bundle(), indent=2) + '\n'
    js_output = 'window.SITE_RECORDS = ' + output.rstrip('\n') + ';\n'
    path = ROOT/'data/site-records.json'
    js_path = ROOT/'data/site-records.js'
    if args.check:
        if not path.exists() or path.read_text() != output:
            raise SystemExit('FAIL stale site records: run python3 tools/site_records.py')
        if not js_path.exists() or js_path.read_text() != js_output:
            raise SystemExit('FAIL stale site records JS: run python3 tools/site_records.py')
    else:
        path.write_text(output)
        js_path.write_text(js_output)
    print('PASS site records, source metadata and imagery hashes')


if __name__ == '__main__':
    main()
