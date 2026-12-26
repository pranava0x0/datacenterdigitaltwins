#!/usr/bin/env python3
"""Acquire immutable PowerX evidence and replay an exact workload selection offline.

Research only: this does not change a twin's power, cooling or facility model.
Standard library; see docs/workload-energy.md for boundaries and review gates.
"""
import argparse
from collections import Counter
from datetime import date, datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

BASE = 'https://inferencex.semianalysis.com'
METRICS = ('avg_power_w', 'avg_total_gpu_power_w', 'total_gpu_energy_j',
           'joules_per_output_token', 'total_generation_tokens', 'duration_seconds')


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def digest(body):
    return hashlib.sha256(body).hexdigest()


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def positive(value):
    return number(value) and value > 0


def nonnegative(value):
    return number(value) and value >= 0


def numeric_equal(value, expected):
    return number(value) and value == expected


def decode(body):
    def invalid(value):
        raise ValueError('Non-finite JSON value: ' + value)
    return json.loads(body, parse_constant=invalid)


def select(rows, scope):
    if not isinstance(rows, list) or any(not isinstance(r, dict) or
            not isinstance(r.get('metrics'), dict) for r in rows):
        raise ValueError('Expected benchmark array with metrics objects')
    selected = []
    for row in rows:
        m = row['metrics']
        if (numeric_equal(m.get('power_valid'), 1) and
                numeric_equal(m.get('power_metric_schema_version'), 2) and
                row.get('benchmark_type') == 'single_turn' and
                numeric_equal(row.get('isl'), scope['isl']) and
                numeric_equal(row.get('osl'), scope['osl']) and
                row.get('model') == scope['raw_model']):
            if row.get('id') is None:
                raise ValueError('Selected observation missing id')
            selected.append(row)
    if len({str(r['id']) for r in selected}) != len(selected):
        raise ValueError('Duplicate selected observation id')
    return sorted(selected, key=lambda r: str(r['id']))


def review(row, as_of):
    """Diagnostics flag scope conflicts; they do not rewrite upstream measurements."""
    issues = []
    m = row['metrics']
    for key in METRICS:
        value = m.get(key)
        if value is not None and (not number(value) or value < 0):
            issues.append('invalid_metric:' + key)
    try:
        observed = date.fromisoformat(row.get('date', ''))
        if observed > date.fromisoformat(as_of):
            issues.append('observation_after_cutoff')
    except (ValueError, TypeError):
        issues.append('missing_or_invalid_observation_date')
    prefill, decode_count = row.get('num_prefill_gpu'), row.get('num_decode_gpu')
    count = None
    if positive(prefill) and positive(decode_count):
        if row.get('disagg') is True:
            count = prefill + decode_count
        elif row.get('disagg') is False and prefill == decode_count:
            count = decode_count  # mirrored roles share GPUs; never sum them
    if count is None:
        issues.append('gpu_count_scope_unresolved')
    elif nonnegative(m.get('avg_power_w')) and nonnegative(m.get('avg_total_gpu_power_w')):
        expected = count * m['avg_power_w']
        total = m['avg_total_gpu_power_w']
        if abs(expected - total) > max(1, .05 * total):
            issues.append('gpu_count_power_scope_mismatch')
    # Check only independently supplied numerators/denominators, never inferred ones.
    if (positive(m.get('total_generation_tokens')) and
            nonnegative(m.get('total_gpu_energy_j')) and
            nonnegative(m.get('joules_per_output_token'))):
        expected = m['total_gpu_energy_j'] / m['total_generation_tokens']
        if not math.isclose(expected, m['joules_per_output_token'], rel_tol=.01, abs_tol=1e-6):
            issues.append('energy_token_closure_mismatch')
    return issues


def report(rows, manifest):
    scope = manifest['scope']
    selected = select(rows, scope)
    coverage = {}
    for key in METRICS:
        available = sum(number(r['metrics'].get(key)) and r['metrics'][key] >= 0 for r in selected)
        coverage[key] = dict(available_rows=available, unavailable_rows=len(selected)-available)
    reviews = {str(r['id']): review(r, scope['as_of']) for r in selected}
    return dict(
        schema_version=1, kind='powerx-workload-evidence', scope=scope,
        provenance=manifest, returned_rows=len(rows), selected_rows=len(selected),
        hardware_counts=dict(sorted(Counter(r.get('hardware', 'unknown') for r in selected).items())),
        observation_dates=sorted({r['date'] for r in selected if isinstance(r.get('date'), str)}),
        metric_coverage=coverage,
        review_issue_counts=dict(sorted(Counter(i for v in reviews.values() for i in v).items())),
        observation_review=reviews, calibration_status='research-only; not applied to any twin',
        boundaries=dict(
            avg_power_w='Measured mean watts per GPU, upstream-reported.',
            joules_per_output_token='Measured whole-deployment GPU joules / generated output tokens; includes the measured workload, not decode-only energy.',
            provisioned_power='Capacity planning assumption, not an energy measurement; not imported as measured power.',
            facility_energy='Unavailable. GPU energy excludes other IT and facility overhead; no PUE or water inference.'),
        limitations=[
            'StrictV2 is an upstream validity verdict, not independent calibration or sensor verification.',
            'Match hardware, model release, precision, framework/image, concurrency, topology, offload, token lengths and latency requirements before use.',
            'Do not apply B200 or MI355X observations to GB300, MI455X or Rubin twins.',
            'GPU-count consistency uses a 5% / 1 W diagnostic tolerance, not a sensor uncertainty estimate; reconcile flagged scope/window metadata.',
            'Missing metrics remain missing or null. A zero is preserved, not interpreted as free energy.',
            'Source authenticity, reuse terms, raw telemetry, idle power and held-out site measurements require review before calibration.'
        ], rows=selected)


def acquire(destination, scope):
    destination.mkdir(parents=True, exist_ok=False)
    urls = dict(benchmarks=BASE + '/api/v1/benchmarks?' + urlencode(dict(
        model=scope['display_model'], date=scope['as_of'], powerValid='strictV2')),
        contract=BASE + '/api/openapi.json', page=BASE + '/pwx')
    requests = {}
    for key, url in urls.items():
        with urlopen(url, timeout=60) as response:
            body = response.read()
            record = dict(url=url, resolved_url=response.url, status=response.status,
                          retrieved_at=datetime.now(timezone.utc).isoformat(),
                          file=key + ('.html' if key == 'page' else '.json'),
                          sha256=digest(body), bytes=len(body))
        (destination / record['file']).write_bytes(body)
        requests[key] = record
    rows = decode((destination / requests['benchmarks']['file']).read_bytes())
    decode((destination / requests['contract']['file']).read_bytes())
    page = (destination / requests['page']['file']).read_text()
    manifest = dict(schema_version=1, producer='tools/research/powerx.py', scope=scope,
                    requests=requests, source_review=dict(
                        unofficial_deployment_notice='Unofficial Deployment' in page,
                        authenticity='unresolved; manually verify publisher provenance before calibration',
                        data_license='not established; code repository license does not establish API data terms'))
    result = report(rows, manifest)
    (destination / 'result.json').write_bytes(encoded(result))
    # Commit completion only after all evidence and selection succeeded.
    (destination / 'manifest.json').write_bytes(encoded(manifest))
    return result


def replay(directory):
    manifest = decode((directory / 'manifest.json').read_bytes())
    for record in manifest['requests'].values():
        name = record['file']
        if Path(name).name != name:
            raise ValueError('Evidence filename must be local')
        body = (directory / name).read_bytes()
        if digest(body) != record['sha256'] or len(body) != record['bytes']:
            raise ValueError('Evidence hash/size mismatch: ' + name)
    return report(decode((directory / manifest['requests']['benchmarks']['file']).read_bytes()), manifest)


def write_extract(directory, output, body):
    # Resolve symlinks and .. before protecting the immutable source bundle.
    if output.resolve().is_relative_to(directory.resolve()):
        raise ValueError('Export destination must be outside the evidence bundle')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    fetch = sub.add_parser('fetch')
    fetch.add_argument('directory', type=Path)
    fetch.add_argument('--model', required=True)
    fetch.add_argument('--raw-model', required=True)
    fetch.add_argument('--isl', type=int, required=True)
    fetch.add_argument('--osl', type=int, required=True)
    fetch.add_argument('--as-of', required=True)
    verify = sub.add_parser('replay')
    verify.add_argument('directory', type=Path)
    verify.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.command == 'fetch':
        date.fromisoformat(args.as_of)
        if args.isl <= 0 or args.osl <= 0:
            parser.error('Token lengths must be positive')
        result = acquire(args.directory, dict(display_model=args.model, raw_model=args.raw_model,
                         isl=args.isl, osl=args.osl, as_of=args.as_of, benchmark_type='single_turn'))
    else:
        result = replay(args.directory)
        expected = encoded(result)
        if (args.directory / 'result.json').read_bytes() != expected:
            raise ValueError('Stored result differs from deterministic replay')
        if args.output:
            write_extract(args.directory, args.output, expected)
    print(json.dumps({k: result[k] for k in ('selected_rows', 'hardware_counts', 'review_issue_counts')}))


if __name__ == '__main__':
    main()
