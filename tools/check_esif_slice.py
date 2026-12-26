#!/usr/bin/env python3
"""Audit pinned ESIF CSV ZIP prefixes. No fitting, integration, or validation claim.

--power-prefix/--weather-prefix: inspect local pinned prefixes offline.
--fetch: request exactly 1.25 MiB in two HTTP ranges, retaining bytes in memory.
--write: save only derived aggregate JSON. ZIP prefixes do not establish CRC integrity.
"""
import argparse
import collections
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import re
import statistics
import struct
import sys
import urllib.request
from urllib.parse import urlsplit
import zlib

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'research/datasets/esif-bounded-accounting.json'

SOURCES = {
    'PUE': {
        'url': 'https://data.nlr.gov/system/files/300/1757105566-esif.influx.buildingData.PUE.combined.csv.zip',
        'bytes': 1048576, 'archive_bytes': 101449152,
        'sha256': 'c1788c2efd31699a2dd254b81f29a80a3055b3a706df7e8942cc5a766aeda664',
        'member': 'esif.influx.buildingData.PUE.combined.csv',
        'inflate_cap': 32 * 1024 * 1024,
        'schema': ['tags', 'ts', 'cooling_kw', 'energy_reuse', 'ere', 'hvac_kw', 'it_power_kw', 'plug_and_light_kw', 'pue', 'pump_kw', 'day'],
    },
    'outside': {
        'url': 'https://data.nlr.gov/system/files/300/1757105566-esif.influx.buildingData.outside.combined.csv.zip',
        'bytes': 262144, 'archive_bytes': 54673514,
        'sha256': 'b8bf94e6e5216fc2f604149d6893b1053d0c67f68f1512720aeaf93dc43f2fd5',
        'member': 'esif.influx.buildingData.outside.combined.csv',
        'inflate_cap': 8 * 1024 * 1024,
        'schema': ['tags', 'ts', 'outdoor_air_humidity', 'outdoor_air_temp', 'unit', 'day'],
    },
}
START = datetime(2016, 6, 12, 6, tzinfo=timezone.utc)
END = datetime(2016, 6, 13, 6, tzinfo=timezone.utc)
COMPONENTS = ['cooling_kw', 'hvac_kw', 'it_power_kw', 'plug_and_light_kw', 'pump_kw']


def require(condition, message):
    if not condition:
        raise ValueError(message)


class ReviewedRedirect(urllib.request.HTTPRedirectHandler):
    """Permit one publisher-issued signed redirect; never persist its query."""
    def __init__(self, source_url):
        self.source_url = source_url
        self.storage_path = urlsplit(source_url).path.removeprefix('/system')

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        require(req.full_url == self.source_url and target.scheme == 'https'
                and target.hostname == 'nrel-datacat-public-prod.s3.us-west-2.amazonaws.com'
                and target.path == self.storage_path and target.port in (None, 443)
                and target.username is None and target.password is None and not target.fragment,
                'Unreviewed public-data redirect target')
        return super().redirect_request(req, fp, code, msg, headers, newurl)

    def http_error_302(self, req, fp, code, msg, headers):
        # The stdlib handler drains redirect bodies with an unbounded read().
        # This audit permits one exact publisher redirect and reads no body.
        try:
            target = headers.get('location', headers.get('uri'))
            require(target is not None, 'Publisher redirect has no target')
            redirected = self.redirect_request(req, fp, code, msg, headers, target)
        finally:
            fp.close()
        return self.parent.open(redirected, timeout=req.timeout)

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


def get_prefix(label, spec, args):
    size = spec['bytes']
    if args.fetch:
        request = urllib.request.Request(spec['url'], headers={
            'Range': f'bytes=0-{size - 1}', 'Accept-Encoding': 'identity',
        })
        with urllib.request.build_opener(ReviewedRedirect(spec['url'])).open(request, timeout=30) as response:
            require(response.status == 206, 'Server did not honor bounded range')
            expected_range = f"bytes 0-{size - 1}/{spec['archive_bytes']}"
            require(response.headers.get('Content-Range') == expected_range, 'Unexpected Content-Range')
            require(response.headers.get('Content-Length') == str(size), 'Unexpected Content-Length')
            require(response.headers.get('Content-Encoding', 'identity') == 'identity', 'Unexpected content encoding')
            data = response.read(size)  # Never read beyond the approved range.
    else:
        path = args.power_prefix if label == 'PUE' else args.weather_prefix
        require(path.stat().st_size == size, f'{label}: incorrect offline prefix size')
        with path.open('rb') as handle:
            data = handle.read(size)
    require(len(data) == size, f'{label}: truncated prefix')
    require(hashlib.sha256(data).hexdigest() == spec['sha256'], f'{label}: pinned prefix hash mismatch')
    return data


def decode_rows(data, spec):
    require(len(data) >= 30, 'ZIP local header missing')
    header = struct.unpack('<4s5H3I2H', data[:30])
    signature, _, flags, method = header[:4]
    name_size, extra_size = header[-2:]
    require(signature == b'PK\x03\x04', 'Expected first ZIP local-file header')
    require(not flags & 1 and method == 8, 'Expected unencrypted DEFLATE member')
    offset = 30 + name_size + extra_size
    require(offset < len(data), 'ZIP local-header lengths exceed prefix')
    require(data[30:30 + name_size].decode('utf-8') == spec['member'], 'Unexpected first ZIP member')
    inflater = zlib.decompressobj(-15)
    raw = inflater.decompress(data[offset:], spec['inflate_cap'])
    require(not inflater.unconsumed_tail and len(raw) < spec['inflate_cap'], 'Inflation cap reached')
    # Do not flush or pretend a partial compressed member has passed its CRC.
    newline = raw.rfind(b'\n')
    require(newline >= 0, 'No complete CSV line in prefix')
    text = raw[:newline + 1].decode('utf-8')
    reader = csv.DictReader(io.StringIO(text))
    require(reader.fieldnames == spec['schema'], 'Pinned CSV schema changed')
    rows = list(reader)
    for row in rows:
        require(None not in row and all(v is not None for v in row.values()), 'Malformed complete CSV record')
        stamp = row['ts']
        require(re.fullmatch(r'.+ GMT[+-]\d{4} \([^()]+\)', stamp) is not None, 'Missing explicit GMT offset')
        row['_utc'] = datetime.strptime(stamp.split(' (')[0], '%a %b %d %Y %H:%M:%S GMT%z').astimezone(timezone.utc)
    require(bool(rows), 'Empty CSV prefix')
    return rows


def numeric(value):
    try:
        result = float(value)
    except (ValueError, TypeError):
        return None
    return result if math.isfinite(result) else None


def window_info(rows, fields):
    stamps = [r['_utc'] for r in rows]
    deltas = [(b - a).total_seconds() for a, b in zip(stamps, stamps[1:])]
    return {
        'rows': len(rows), 'first_utc': stamps[0].isoformat() if stamps else None,
        'last_utc': stamps[-1].isoformat() if stamps else None,
        'duplicate_timestamp_rows': len(stamps) - len(set(stamps)),
        'backward_timestamp_steps': sum(d < 0 for d in deltas),
        'cadence_seconds_min_median_max': [min(deltas), statistics.median(deltas), max(deltas)] if deltas else None,
        'most_common_cadence_seconds': collections.Counter(deltas).most_common(6),
        'missing_numeric_fields': {f: sum(r[f] == '' for r in rows) for f in fields},
        'invalid_nonempty_numeric_fields': {f: sum(r[f] != '' and numeric(r[f]) is None for r in rows) for f in fields},
    }


def sample_accounting(rows):
    """Sample-sum closure only. No extra pump, reuse credit or time integration."""
    require(bool(rows), 'No complete positive-IT paired rows for accounting')
    require(all(all(numeric(r[f]) is not None and numeric(r[f]) >= 0 for f in COMPONENTS)
                and numeric(r['it_power_kw']) > 0 and numeric(r['pue']) is not None
                and numeric(r['pue']) >= 1 for r in rows), 'Invalid component or published PUE value')
    totals = [math.fsum(float(r[f]) for f in COMPONENTS) for r in rows]
    it_values = [float(r['it_power_kw']) for r in rows]
    total_sum, it_sum = math.fsum(totals), math.fsum(it_values)
    differences = [total / it - float(r['pue']) for total, it, r in zip(totals, it_values, rows)]
    return {
        'formula': '(cooling_kw + hvac_kw + it_power_kw + plug_and_light_kw + pump_kw) / it_power_kw',
        'component_kw_sample_sum': total_sum, 'it_kw_sample_sum': it_sum,
        'ratio_of_matched_sample_sums': total_sum / it_sum,
        'it_weighted_published_pue_sample_ratio': math.fsum(float(r['pue']) * float(r['it_power_kw']) for r in rows) / it_sum,
        'maximum_absolute_row_pue_difference': max(map(abs, differences)),
        'mean_row_pue_difference': statistics.mean(differences),
        'extra_tower_filter_pump_kw_added': 0, 'heat_reuse_credit_subtracted': False,
    }


def audit(args):
    prefixes = {label: decode_rows(get_prefix(label, spec, args), spec) for label, spec in SOURCES.items()}
    windows = {label: [r for r in rows if START <= r['_utc'] < END] for label, rows in prefixes.items()}
    p, w = windows['PUE'], windows['outside']
    require(p and w, 'Selected window has no power or weather rows')
    counts = {label: collections.Counter(r['_utc'] for r in rows) for label, rows in windows.items()}
    # Ambiguous duplicate timestamps are excluded from matched calculations.
    maps = {label: {r['_utc']: r for r in rows if counts[label][r['_utc']] == 1} for label, rows in windows.items()}
    matched = sorted(maps['PUE'].keys() & maps['outside'].keys())
    complete = [maps['PUE'][t] for t in matched
                if all(numeric(maps['PUE'][t][f]) is not None for f in COMPONENTS + ['pue'])
                and numeric(maps['PUE'][t]['it_power_kw']) > 0
                and all(numeric(maps['outside'][t][f]) is not None for f in ['outdoor_air_temp', 'outdoor_air_humidity'])]
    return {
        'scope': 'Bounded operational sample accounting; no fitting or independent physical validation',
        'catalog_url': 'https://data.nlr.gov/submissions/300',
        'schema_version': 1,
        'bounded_input_bytes': sum(s['bytes'] for s in SOURCES.values()),
        'sources': [{k: v for k, v in spec.items() if k != 'inflate_cap'} | {'range': f"bytes=0-{spec['bytes'] - 1}"} for spec in SOURCES.values()],
        'prefix_summary': {label: {
            'complete_csv_rows': len(rows), 'first_utc': rows[0]['_utc'].isoformat(), 'last_utc': rows[-1]['_utc'].isoformat(),
            'epoch_zero_utc_rows': sum(r['_utc'] == datetime(1970, 1, 1, tzinfo=timezone.utc) for r in rows),
            'rows_missing_component_values': sum(any(numeric(r[f]) is None for f in COMPONENTS) for r in rows) if label == 'PUE' else None,
        } for label, rows in prefixes.items()},
        'window': {'start_inclusive_utc': START.isoformat(), 'end_exclusive_utc': END.isoformat(), 'local_description': 'June 12, 2016, MDT (UTC-06:00)', 'selection': 'Chosen for complete power/weather overlap; not random, representative or held out'},
        'power': window_info(p, COMPONENTS + ['pue']),
        'weather': window_info(w, ['outdoor_air_temp', 'outdoor_air_humidity']),
        'schema_and_units': {
            'catalog_weather_names': ['outside_air_temp', 'outside_air_humidity'],
            'observed_weather_names': ['outdoor_air_temp', 'outdoor_air_humidity'],
            'weather_units_from_catalog': {'outdoor_air_temp': 'degrees Fahrenheit', 'outdoor_air_humidity': 'relative humidity percent'},
            'weather_unit_cells_blank_in_window': sum(r['unit'] == '' for r in w),
            'power_component_units_from_catalog': 'kW',
            'energy_reuse_blank_in_window': sum(r['energy_reuse'] == '' for r in p),
            'ere_populated_in_window': sum(r['ere'] != '' for r in p),
        },
        'exact_timestamp_join': {
            'matched_unique_timestamps': len(matched), 'power_row_coverage': len(matched) / len(p), 'weather_row_coverage': len(matched) / len(w),
            'complete_matched_rows_with_positive_it': len(complete),
            'unique_matches_excluded_from_arithmetic': len(matched) - len(complete),
        },
        'accounting': sample_accounting(complete),
        'limitations': [
            'Irregular timestamp intervals are not duration weighted; sample sums are not energy and ratios are not annual PUE.',
            'No full ZIP CRC or full-file integrity check; hashes identify only the exact bounded byte prefixes.',
            'Incomplete trailing CSV line dropped; bounded prefixes do not establish complete archive period or quality.',
            'Potential epoch-like weather sentinel and earlier component-missing power rows require qualification.',
            'Meter calibration, uncertainty and configuration comparability remain unknown.',
            'Accounting consistency is not independent validation of physical predictions or RD115.',
        ],
        'holdout_assignment': None, 'physical_validation_status': 'not-qualified',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='Fetch only the two pinned HTTP ranges (1.25 MiB total); no raw files written')
    parser.add_argument('--power-prefix', type=Path)
    parser.add_argument('--weather-prefix', type=Path)
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--write', action='store_true', help='Write only the derived aggregate report')
    output.add_argument('--check', action='store_true', help='Compare with the checked-in aggregate report')
    args = parser.parse_args()
    if not args.fetch and not (args.power_prefix and args.weather_prefix):
        parser.error('provide both offline prefixes, or explicitly opt into --fetch')
    try:
        report = audit(args)
    except (ValueError, OSError, zlib.error, csv.Error) as error:
        print(json.dumps({'error': str(error)}), file=sys.stderr)
        return 1
    encoded = json.dumps(report, indent=2, allow_nan=False) + '\n'
    if args.write:
        REPORT.write_text(encoded)
    elif args.check:
        require(REPORT.read_text() == encoded, 'ESIF aggregate report differs from pinned prefixes')
        print('PASS bounded ESIF sample accounting; no energy integration or physical validation')
    else:
        print(encoded, end='')
    return 0


if __name__ == '__main__':
    sys.exit(main())
