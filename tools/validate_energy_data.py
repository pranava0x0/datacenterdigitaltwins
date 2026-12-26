#!/usr/bin/env python3
"""Offline ingestion/arithmetic audit of the pinned public AAU HEATWISE v2 archive.

No model is fitted or physically validated. No archive members are extracted.
"""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'research/datasets/heatwise-aau-v2.tar.xz'
REPORT = ROOT / 'research/datasets/heatwise-aau-validation.json'
SHA256 = '237f7bcaac24023a0517bd0b93537406c7f7aad80751b94a073bc1e16c3a4cb5'
MD5 = 'e5b90aaaee89edcc7c7382937e5ad66e'
SIZE = 103540
HEADERS = ['time', 'Inlet Temp Avg', 'Outlet Avg Temp', 'Cooling Supply Average',
           'Cooling Return Average', 'P_IT', 'P_DC']
CONFIGS = ['Baseline', 'Plate', 'Wall', 'PlateWall']
LOADS = [25, 50, 75, 100]
MEMBERS = {f'AAU/{config}Test_{load}percent.csv': (config, load)
           for config in CONFIGS for load in LOADS}


def parse_csv(text):
    """Reject bad/nonfinite/irregular pairs; skip only recorded trailing blanks."""
    rows = csv.reader(io.StringIO(text))
    if next(rows, None) != HEADERS:
        raise ValueError('CSV schema differs from the pinned seven-column archive')
    samples, trailing_blanks = [], 0
    for number, row in enumerate(rows, 2):
        if not row or all(not cell.strip() for cell in row):
            trailing_blanks += 1
            continue
        if trailing_blanks:
            raise ValueError(f'row {number}: interior blank row; no silent filtering')
        if len(row) != len(HEADERS):
            raise ValueError(f'row {number}: missing or extra columns')
        try:
            values = [Decimal(cell.strip()) for cell in row]
        except InvalidOperation as exc:
            raise ValueError(f'row {number}: invalid numeric cell') from exc
        if not all(value.is_finite() for value in values):
            raise ValueError(f'row {number}: nonfinite numeric cell')
        if values[5] <= 0 or values[6] < values[5]:
            raise ValueError(f'row {number}: requires P_IT > 0 and P_DC >= P_IT')
        if values[0] != Decimal(2 * len(samples)):
            raise ValueError(f'row {number}: expected numeric time 0, 2, 4, ...; unit unknown')
        samples.append(values)
    if not samples:
        raise ValueError('no paired samples')
    it_sum = sum(row[5] for row in samples)
    dc_sum = sum(row[6] for row in samples)
    return dict(paired_rows=len(samples), trailing_blank_rows_skipped=trailing_blanks,
                invalid_rows_discarded=0, time_start=float(samples[0][0]),
                time_end=float(samples[-1][0]), time_step=2,
                sum_p_it_sample_values=float(it_sum), sum_p_dc_sample_values=float(dc_sum),
                ratio_of_paired_power_sums=round(float(dc_sum / it_sum), 10))


def audit_archive(payload):
    if len(payload) != SIZE or hashlib.sha256(payload).hexdigest() != SHA256:
        raise ValueError('archive does not match pinned v2 bytes and SHA256')
    files = {}
    with tarfile.open(fileobj=io.BytesIO(payload), mode='r:xz') as archive:
        for member in archive.getmembers():
            if member.isdir() and member.name.rstrip('/') == 'AAU':
                continue
            if not member.isfile() or member.name not in MEMBERS or member.name in files:
                raise ValueError('unexpected, duplicate or nonregular archive member')
            if member.size > 100000:
                raise ValueError('oversized archive member')
            # Read in memory only; never extract paths, links or device members.
            with archive.extractfile(member) as stream:
                raw = stream.read(100001)
            parsed = parse_csv(raw.decode('utf-8-sig'))
            if parsed['paired_rows'] != 720:
                raise ValueError(f'{member.name}: expected 720 paired rows')
            config, load = MEMBERS[member.name]
            files[member.name] = dict(configuration=config, nominal_load_percent=load, **parsed)
    if set(files) != set(MEMBERS):
        raise ValueError('configuration/load coverage is incomplete')
    return dict(
        schema_version=1, scope='AAU ingestion and paired-power arithmetic only; no RD115 calibration',
        source=dict(id='heatwise-aau-zenodo-24831920-v2',
                    title='Dataset for Field Validation of KPI-Informed Energy Efficiency Improvements in Two Small Data Centers',
                    creators=['Simon Pommerencke Melgaard', 'Thomas Juul', 'Jesper Ellerbæk Nielsen',
                              'Wojciech Szeliga', 'Ariel Oleksiak', 'Mustafa Kuzay', 'Ender Demirel'],
                    version='v2', published='2026-12-04', reviewed='2026-12-26', reviewed_timezone='UTC',
                    doi='10.5281/zenodo.24831920', catalog='https://zenodo.org/records/24831920',
                    archive_url='https://zenodo.org/records/24831920/files/AAU.tar.xz?download=1',
                    archive_bytes=SIZE, archive_sha256=SHA256, publisher_md5=MD5,
                    license='CC-BY-4.0', license_url='https://creativecommons.org/licenses/by/4.0/',
                    modification='Source archive unmodified; derived report excludes only recorded trailing blank rows.'),
        observed_schema=HEADERS, catalog_discrepancy='The catalog lists calculated KPIs including PUE; the pinned AAU archive has only these seven columns. No independent reported PUE is present.',
        time=dict(kind='numeric coordinate', step=2, elapsed_unit=None, calendar_start=None, timezone=None),
        measurement_boundary='Catalog labels P_DC total data-center power; meter scope/location are unqualified, not whole-campus demand.',
        units=dict(power_native_unit=None, temperature_native_unit=None,
                   ratio='dimensionless, conditional on P_IT/P_DC using the same power unit'),
        method='Ratio of sums of all finite paired P_DC/P_IT samples on an equal-step numeric grid; not mean instantaneous ratios and not energy totals. Invalid nonblank rows reject the file.',
        coverage=dict(csv_files=len(files), paired_rows=sum(f['paired_rows'] for f in files.values()),
                      trailing_blank_rows_skipped=sum(f['trailing_blank_rows_skipped'] for f in files.values()),
                      configurations=CONFIGS, nominal_load_percent=LOADS),
        cases={name: files[name] for name in sorted(files)},
        annual_energy=None, independent_reported_pue=None, holdout_assignment=None,
        validation=dict(stage='ingestion-and-arithmetic-check', model_predictions_compared=False,
                        physical_rd115_validation='not-established'),
        limitations=['Numeric time is not converted to minutes, seconds, timestamps or kWh.',
                     'Power and temperature units, meter calibration/uncertainty and exact measurement boundary require qualification.',
                     'Configuration/load-specific ratios are not site-agnostic PUE or a transfer calibration for RD115.',
                     'If fitting later, reserve entire configuration/load cases before fitting; no random-row pseudo holdout.',
                     'PSNC is not ingested; its catalog states power measurements were unavailable.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='regenerate the derived public report')
    args = parser.parse_args()
    with ARCHIVE.open('rb') as source:
        report = audit_archive(source.read(SIZE + 1))
    encoded = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    if args.write:
        REPORT.write_text(encoded)
    elif REPORT.read_text() != encoded:
        raise SystemExit('stale AAU audit: run python3 tools/validate_energy_data.py --write')
    print(f"PASS AAU: {report['coverage']['csv_files']} files, {report['coverage']['paired_rows']} paired rows; ingestion/math only")


if __name__ == '__main__':
    main()
