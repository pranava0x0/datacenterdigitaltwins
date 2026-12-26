#!/usr/bin/env python3
"""Validate additive parameter evidence and observations; publish offline coverage.

Does not change solver inputs or certify physical accuracy. --check is suitable
for a packaging gate; --diagnostics reports coverage without writing artifacts.
"""
import argparse
import ast
from datetime import date
import json
import math
from pathlib import Path
import re
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
CONFIDENCE = ('confirmed', 'reported', 'estimate', 'unknown')
KINDS = ('calibrated-measurement', 'resident-report', 'resident-phone', 'independent-model', 'model-output')
UNITS = ('units', 'kW', 'MW', 'MVA', 'm', 'm2', 'm3', 'degC', 'fraction', 'L/min', 'dB', 'dB(A)', 'dB(C)', 'dB(A) Lw', 'dB Lw', 'dimensionless')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, required, optional=(), context='record'):
    require(isinstance(value, dict), f'{context}: expected object')
    require(set(required) <= value.keys(), f'{context}: missing fields {sorted(set(required) - value.keys())}')
    require(value.keys() <= set(required) | set(optional), f'{context}: unknown fields {sorted(value.keys() - set(required) - set(optional))}')


def text(value, context):
    require(isinstance(value, str) and bool(value.strip()), f'{context}: nonempty text required')


def dated(value, context, nullable=False):
    if value is None and nullable:
        return
    require(isinstance(value, str), f'{context}: ISO date required')
    try:
        require(date.fromisoformat(value).isoformat() == value, f'{context}: canonical ISO date required')
    except ValueError as error:
        raise ValueError(f'{context}: invalid ISO date') from error


def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f'{path}: duplicate JSON key {key}')
            result[key] = value
        return result
    def nonfinite(value):
        raise ValueError(f'{path}: nonfinite JSON constant {value}')
    return json.loads(Path(path).read_text(), object_pairs_hook=unique, parse_constant=nonfinite)


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def datum(value, context):
    require(value is None or number(value) or (isinstance(value, list) and bool(value) and all(number(x) or isinstance(x, list) and x and all(number(n) for n in x) for x in value)), f'{context}: finite numeric value, numeric array or null required (unknown is not zero/text)')


def local(root, relative):
    text(relative, 'path')
    p = (root / relative).resolve()
    require(not Path(relative).is_absolute() and p.is_relative_to(root.resolve()), f'unsafe path: {relative}')
    require(p.is_file(), f'missing local evidence/input: {relative}')
    return p


def target_value(root, target):
    fields(target, ('path', 'format', 'locator'), context='target')
    p = local(root, target['path'])
    text(target['locator'], 'target locator')
    if target['format'] == 'python-parameter':
        tree = ast.parse(p.read_text())
        assignments = [n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'P' for t in n.targets)]
        require(len(assignments) == 1, 'target: expected one literal P = dict(...)')
        call = assignments[0].value
        require(isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == 'dict' and not call.args, 'target: unsupported parameter declaration')
        values = {k.arg: ast.literal_eval(k.value) for k in call.keywords}
        require(target['locator'] in values, 'target: missing Python parameter')
        override = p.with_name('params.json')
        if override.exists():
            values.update(load_json(override))
        return values[target['locator']]
    require(target['format'] == 'json-pointer', 'target: unsupported format')
    pointer = target['locator']
    require(pointer.startswith('/') and not re.search(r'~(?![01])', pointer), 'target: invalid JSON pointer')
    value = load_json(p)
    try:
        for segment in pointer[1:].split('/'):
            key = segment.replace('~1', '/').replace('~0', '~')
            value = value[int(key)] if isinstance(value, list) and re.fullmatch(r'0|[1-9][0-9]*', key) else value[key]
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise ValueError('target: unresolved JSON pointer') from error
    return value


def sources(records, root):
    require(isinstance(records, list), 'sources: expected list')
    result = {}
    for source in records:
        fields(source, ('id', 'title', 'url', 'accessed', 'primary', 'review', 'archive'), context='source')
        for key in ('id', 'title'):
            text(source[key], f'source {key}')
        require(source['id'] not in result, 'duplicate source id')
        url = urlparse(source['url'])
        require(url.scheme == 'https' and bool(url.netloc), 'source: valid HTTPS URL required')
        dated(source['accessed'], 'source accessed', nullable=True)
        require(type(source['primary']) is bool, 'source primary: boolean required')
        require(source['review'] in ('primary-reviewed', 'prior-review', 'reported-lead'), 'source: invalid review')
        if source['archive'] is not None:
            local(root, source['archive'])
        result[source['id']] = source
    return result


def references(refs, known, context):
    require(isinstance(refs, list), f'{context}: expected source references')
    ids = set()
    for ref in refs:
        fields(ref, ('source_id', 'locator'), context=context)
        require(ref['source_id'] in known and ref['source_id'] not in ids, f'{context}: missing/duplicate source reference')
        text(ref['locator'], f'{context} locator')
        ids.add(ref['source_id'])
    return ids


def evidence(record, root, catalog, known):
    fields(record, ('schema_version', 'updated', 'sources', 'twins'), context='evidence')
    require(type(record['schema_version']) is int and record['schema_version'] == 1, 'evidence: unsupported schema')
    dated(record['updated'], 'evidence updated')
    require(isinstance(record['twins'], dict), 'twins: expected object')
    for tid, twin in record['twins'].items():
        require(tid in catalog, f'unknown twin {tid}')
        fields(twin, ('inventory_scope', 'required_parameters', 'limitations', 'claims'), context=tid)
        text(twin['inventory_scope'], 'inventory scope')
        required = twin['required_parameters']
        require(isinstance(required, list) and bool(required) and all(isinstance(k, str) and k.strip() for k in required) and len(set(required)) == len(required), f'{tid}: unique required parameters needed')
        require(isinstance(twin['limitations'], list) and bool(twin['limitations']), f'{tid}: limitations required')
        for limitation in twin['limitations']:
            text(limitation, 'limitation')
        require(isinstance(twin['claims'], list), 'claims: expected list')
        seen = set()
        for claim in twin['claims']:
            fields(claim, ('parameter', 'value', 'unit', 'confidence', 'sources', 'scope', 'phase', 'status', 'rationale', 'uncertainty', 'validation', 'target'), optional=('model_value',), context=f'{tid} claim')
            parameter = claim['parameter']
            text(parameter, 'parameter')
            require(parameter in required and parameter not in seen, f'{tid}: unlisted/duplicate parameter {parameter}')
            seen.add(parameter)
            for key in ('scope', 'phase', 'status', 'rationale', 'uncertainty'):
                text(claim[key], f'{parameter} {key}')
            require(claim['confidence'] in CONFIDENCE, 'claim: invalid confidence')
            require(claim['unit'] in UNITS, 'claim: unsupported unit')
            datum(claim['value'], parameter)
            if claim['value'] is not None and claim['unit'] == 'fraction':
                require(number(claim['value']) and 0 <= claim['value'] <= 1, 'claim: fraction must be between zero and one')
            if claim['value'] is not None and claim['unit'] == 'units':
                require(type(claim['value']) is int and claim['value'] >= 0, 'claim: unit count must be a nonnegative integer')
            require((claim['value'] is None) == (claim['confidence'] == 'unknown'), 'claim: null must mean unknown; unknown must be null')
            refs = references(claim['sources'], known, parameter)
            if claim['confidence'] in ('confirmed', 'reported'):
                require(bool(refs), f'{parameter}: sourced claim needs references')
            if claim['confidence'] == 'confirmed':
                require(any(known[s]['primary'] and known[s]['review'] == 'primary-reviewed' for s in refs), f'{parameter}: confirmed requires reviewed primary source')
            # Validation is deliberately independent of source confidence. Physical
            # validation is not asserted by this first migration of evidence.
            require(claim['validation'] == 'not-validated', 'claim: physical validation requires a separately reviewed validation study')
            if 'model_value' in claim:
                require(claim['value'] is None and claim['target'] is not None, 'model_value: only an unknown physical value with a model target')
                datum(claim['model_value'], 'model_value')
                require(claim['model_value'] is not None, 'model_value cannot be null')
            if claim['target'] is not None:
                require('model_value' in claim or claim['value'] is not None, 'unknown target needs explicit model_value')
                actual = target_value(root, claim['target'])
                require(actual == claim.get('model_value', claim['value']) and type(actual) is not bool, f'{tid}/{parameter}: target value mismatch')
    return record


def eligibility(observation):
    """A metadata gate, never a physical validation result or residual."""
    reasons = []
    if observation['kind'] != 'calibrated-measurement':
        reasons.append('Observation is not a calibrated field measurement')
    if observation['value']['numeric'] is None:
        reasons.append('No single numeric observation (reported prose preserved)')
    for key in ('statistic', 'weighting', 'averaging_seconds'):
        if observation['metric'][key] is None:
            reasons.append(f'Unknown metric {key}')
    if observation['receptor']['id'] is None or observation['receptor']['coordinates'] is None:
        reasons.append('Exact receptor identity/coordinates unknown')
    if observation['operating_state'] is None:
        reasons.append('Matched operating state unknown')
    if observation['instrument']['calibration'] is None:
        reasons.append('Instrument calibration unknown')
    if observation['comparison'] is None:
        reasons.append('No frozen model comparison with matched boundaries')
    return dict(eligible=not reasons, reasons=reasons)


def observations(record, root, catalog, known):
    fields(record, ('schema_version', 'updated', 'sites'), context='observations')
    require(type(record['schema_version']) is int and record['schema_version'] == 1, 'observations: unsupported schema')
    dated(record['updated'], 'observations updated')
    require(isinstance(record['sites'], dict), 'observation sites: expected object')
    seen = set()
    for tid, site in record['sites'].items():
        require(tid in catalog, f'observation: unknown twin {tid}')
        fields(site, ('inputs_checked', 'staleness_note', 'observations'), context=tid)
        dated(site['inputs_checked'], 'inputs checked')
        text(site['staleness_note'], 'staleness note')
        require(isinstance(site['observations'], list), 'observations: expected list')
        for obs in site['observations']:
            fields(obs, ('id', 'kind', 'date', 'value', 'metric', 'receptor', 'operating_state', 'instrument', 'uncertainty', 'sources', 'comparison', 'legacy'), context='observation')
            text(obs['id'], 'observation id')
            require(obs['id'] not in seen, 'duplicate observation id')
            seen.add(obs['id'])
            require(obs['kind'] in KINDS, 'invalid observation kind')
            fields(obs['date'], ('label', 'start', 'end'), context='observation date')
            text(obs['date']['label'], 'date label')
            for key in ('start', 'end'):
                dated(obs['date'][key], f'observation {key}', nullable=True)
            if obs['date']['start'] and obs['date']['end']:
                require(obs['date']['start'] <= obs['date']['end'], 'reversed observation dates')
            fields(obs['value'], ('numeric', 'unit', 'text'), context='observation value')
            require(obs['value']['numeric'] is None or number(obs['value']['numeric']), 'observation numeric: finite number or null required')
            require(obs['value']['unit'] in ('dB', 'dB(A)', 'dB(C)'), 'invalid observation unit')
            text(obs['value']['text'], 'observation original text')
            fields(obs['metric'], ('quantity', 'statistic', 'weighting', 'averaging_seconds', 'description'), context='metric')
            require(obs['metric']['quantity'] == 'sound-pressure-level', 'unsupported metric quantity')
            require(obs['metric']['weighting'] in (None, 'A', 'C', 'Z'), 'invalid weighting')
            require(obs['metric']['statistic'] in (None, 'Leq', 'Lmax', 'Lmin', 'L10', 'L50', 'L90'), 'invalid sound statistic')
            require(obs['metric']['averaging_seconds'] is None or number(obs['metric']['averaging_seconds']) and obs['metric']['averaging_seconds'] > 0, 'invalid averaging duration')
            text(obs['metric']['description'], 'metric description')
            fields(obs['receptor'], ('id', 'coordinates', 'distance_m', 'description'), context='receptor')
            if obs['receptor']['id'] is not None:
                text(obs['receptor']['id'], 'receptor id')
            coords = obs['receptor']['coordinates']
            require(coords is None or isinstance(coords, list) and len(coords) == 2 and all(number(n) for n in coords) and -180 <= coords[0] <= 180 and -90 <= coords[1] <= 90, 'coordinates must be [longitude, latitude] or null')
            distance = obs['receptor']['distance_m']
            require(distance is None or number(distance) and distance >= 0, 'distance must be nonnegative or null')
            text(obs['receptor']['description'], 'receptor description')
            fields(obs['instrument'], ('model', 'calibration', 'method'), context='instrument')
            for val in obs['instrument'].values():
                if val is not None:
                    text(val, 'instrument metadata')
            if obs['operating_state'] is not None:
                text(obs['operating_state'], 'operating state')
            text(obs['uncertainty'], 'observation uncertainty')
            require(bool(references(obs['sources'], known, 'observation')), 'observation source required')
            # Future comparison records need their own study schema; prevent a
            # bare boolean or descriptive string from masquerading as a match.
            require(obs['comparison'] is None, 'comparison: matched study schema is not implemented; leave null')
            if obs['legacy'] is not None:
                fields(obs['legacy'], ('path', 'locator', 'kind', 'is_model'), context='legacy')
                legacy = target_value(root, dict(path=obs['legacy']['path'], format='json-pointer', locator=obs['legacy']['locator']))
                expected_kind = {'resident_measured': 'resident-report', 'resident_phone': 'resident-phone', 'complaint_reported': 'resident-report', 'independent_model': 'independent-model'}
                require(legacy['kind'] == obs['legacy']['kind'] and type(obs['legacy']['is_model']) is bool and legacy['is_model'] == obs['legacy']['is_model'], 'legacy observation type mismatch')
                require(obs['kind'] == expected_kind.get(legacy['kind']), 'legacy observation kind cannot be upgraded')
                require(obs['value']['text'] == legacy['value'] and obs['date']['label'] == legacy['date'] and obs['receptor']['distance_m'] == legacy['distance_m'], 'legacy prose/date/distance must be preserved')
                require(obs['metric']['description'] == legacy['metric'], 'legacy metric description must be preserved')
                require(any(known[ref['source_id']]['url'] == legacy['url'] for ref in obs['sources']), 'legacy observation source URL must be preserved')
                require(obs['value']['numeric'] is None, 'legacy prose observations must not be converted to a numeric midpoint or estimate')
            if obs['kind'] == 'calibrated-measurement':
                require(number(obs['value']['numeric']) and all(obs['instrument'].values()), 'calibrated-measurement requires numeric value, instrument, calibration and method')
                require(obs['date']['start'] is not None, 'calibrated-measurement needs an exact measurement start date')
                require(any(known[ref['source_id']]['primary'] and known[ref['source_id']]['review'] == 'primary-reviewed' for ref in obs['sources']), 'calibrated-measurement requires a reviewed primary measurement source')
    return record


def bundle(root=ROOT):
    root = Path(root)
    catalog = {row['id']: row for row in load_json(root/'twins/catalog.json')}
    authored = load_json(root/'research/evidence/model-evidence.json')
    observed = load_json(root/'research/observations/noise.json')
    known = sources(authored['sources'], root)
    evidence(authored, root, catalog, known)
    observations(observed, root, catalog, known)
    result = dict(schema_version=1, updated=max(authored['updated'], observed['updated']), note='Pilot evidence inventory. Source confidence is separate from physical validation. Coverage applies only to the declared parameter inventory; it is not whole-model completeness. Eligibility is metadata readiness, never proof of agreement.', sources=authored['sources'], twins={})
    for tid, row in catalog.items():
        twin = authored['twins'].get(tid)
        site = observed['sites'].get(tid, {})
        readings = [dict(obs, eligibility=eligibility(obs)) for obs in site.get('observations', [])]
        claims = twin['claims'] if twin else []
        required = twin['required_parameters'] if twin else []
        by_confidence = {c: sum(claim['confidence'] == c for claim in claims) for c in CONFIDENCE}
        covered = {c['parameter'] for c in claims if c['confidence'] != 'unknown'}
        result['twins'][tid] = dict(
            inventory_scope=twin['inventory_scope'] if twin else 'Parameter inventory has not been migrated',
            limitations=twin['limitations'] if twin else ['No parameter-level coverage claim is available'],
            coverage=dict(status='pilot' if twin else 'not-migrated', total_parameters=len(required) if twin else None,
                          documented_parameters=len(covered), by_confidence=by_confidence,
                          uncovered_parameters=[p for p in required if p not in covered]),
            claims=claims, observations=readings,
            inputs_checked=site.get('inputs_checked'), staleness_note=site.get('staleness_note'),
            validation=dict(status='not-validated', observation_count=len(readings), eligible_observations=sum(obs['eligibility']['eligible'] for obs in readings),
                            reason='No matched calibrated field measurements and reviewed validation study are available'))
    return result


def serialized(root=ROOT):
    return json.dumps(bundle(root), indent=2, allow_nan=False) + '\n'


def check(root=ROOT):
    output = serialized(root)
    path = Path(root)/'data/model-evidence.json'
    require(path.exists() and path.read_text() == output, 'stale model evidence: run python3 tools/model_evidence.py')
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--diagnostics', action='store_true')
    args = parser.parse_args()
    try:
        if args.check:
            check()
        elif not args.diagnostics:
            (ROOT/'data/model-evidence.json').write_text(serialized())
        report = bundle()
    except (ValueError, KeyError, TypeError, OSError, SyntaxError) as error:
        raise SystemExit(f'FAIL model evidence: {error}') from error
    for tid, twin in report['twins'].items():
        if twin['coverage']['status'] == 'pilot' or twin['observations']:
            c, v = twin['coverage'], twin['validation']
            print(f'{tid}: {c["documented_parameters"]}/{c["total_parameters"] if c["total_parameters"] is not None else "unknown"} pilot parameters documented; {v["eligible_observations"]}/{v["observation_count"]} observations eligible; not validated')
    print('PASS evidence structure, references, units, input locators and observation eligibility')


if __name__ == '__main__':
    main()
