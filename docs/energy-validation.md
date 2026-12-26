# Measured-data ingestion and accounting

These checks qualify file ingestion and arithmetic. They do not fit a twin,
compare physical model predictions or establish independent holdout accuracy.
No thermal, electrical, water or acoustic model output changes.

## AAU HEATWISE v2

The unmodified 103,540-byte archive is pinned at
`research/datasets/heatwise-aau-v2.tar.xz`. The derived report is
`research/datasets/heatwise-aau-validation.json`.

Source: Melgaard, Juul, Nielsen, Szeliga, Oleksiak, Kuzay and Demirel,
*Dataset for Field Validation of KPI-Informed Energy Efficiency Improvements in
Two Small Data Centers*, v2, December 4, 2026,
[DOI 10.5281/zenodo.24831920](https://zenodo.org/records/24831920),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution, license,
original download URL, publisher MD5 and local SHA-256 are retained in the report.
The archive bytes are unchanged; the JSON is a derived audit with recorded blank-row exclusions.

```sh
python3 tools/validate_energy_data.py
python3 tools/validate_energy_data.py --write
python3 -S -m unittest discover -s tests -p test_energy_data.py
```

The default command checks report freshness offline. The parser checks the
archive identity before reading members in memory; it never extracts files.
It requires the actual seven-column schema, all 16 configuration/load cases,
720 paired rows per case, finite values, positive IT power and data-center power
at least IT power. Only trailing blank rows are excluded and counted (five in
total). Interior blanks, invalid pairs, schema drift or irregular numeric time
reject the file rather than silently biasing the ratio.

The reported quantity is `sum(P_DC) / sum(P_IT)` over equal-step paired samples,
not the unweighted mean of per-row ratios. Baseline 25%, baseline 100% and
PlateWall 100% give approximately 3.4998, 2.9753 and 1.9133 respectively.
These are configuration-specific descriptive ratios, not site-independent
performance or a causal retrofit estimate. The catalog lists calculated KPIs,
but the pinned CSVs contain no independent reported PUE. Numeric time 0–1438
advances by 2; its unit/calendar and the native power/temperature units are not
established by this check. No seconds, minutes, kWh or annual energy is invented.
Meter scope/calibration and whole-campus boundaries remain unqualified. PSNC
is not ingested; the source catalog states its power measurements were unavailable.

## Bounded ESIF accounting

`research/datasets/esif-bounded-accounting.json` records a separate public
operational sample inspection from [DOE/NLR catalog 300](https://data.nlr.gov/submissions/300).
The checker requests only two pinned HTTP byte ranges totaling 1.25 MiB, or
reads exact local prefixes. It verifies their hashes and bounds inflation.
Stable publisher URLs are retained. One reviewed publisher redirect to the exact
storage object is allowed; temporary signed query strings are never recorded.
Full ZIP CRC and complete-file integrity cannot be established from these prefixes.

```sh
# Explicit optional network check; no raw files are saved.
python3 tools/check_esif_slice.py --fetch --check
# Offline reproduction when the two exact prefixes are available:
python3 tools/check_esif_slice.py --power-prefix /path/power.part --weather-prefix /path/weather.part --check
python3 -S -m unittest discover -s tests -p test_esif_slice.py
```

`--write` regenerates only the aggregate JSON; omitting `--write`/`--check`
prints it. CI uses offline parser/accounting tests and the AAU source fixture;
it does not fetch ESIF archives. Toy unit-test rows are not measured holdouts.

Explicit GMT offsets are converted to UTC before exact timestamp joins. The
selected June 12, 2016 MDT window has 1,440 complete, unique matched power/weather
samples; cadence is irregular (2/60/250 seconds min/median/max). No interpolation
or nearest-neighbor weather substitution is used. Ambiguous duplicate timestamps
are excluded, and unmatched/incomplete counts are reported. Earlier power-prefix
rows have missing components and weather includes an epoch-like row; those
prefixes do not establish global data quality or the full measurement period.
In the inspected power prefix, 136,484 of 150,157 rows lack component values.
The complete overlap window was deliberately selected for ingestion/accounting,
not as a random, representative or held-out performance sample.

The sample-sum component/IT ratio is about 1.026368492; reconstructed row PUE
and published rounded PUE differ by at most about 0.000500. This checks accounting
consistency, not independent physical predictions. No duration weighting or energy
integration is performed. The [facility metering description](https://www.nlr.gov/computational-science/measuring-efficiency-pue)
identifies allocated/fixed contributions; the tower-filter pump is already in
cooling, so 2.67 kW is not added again. Heat reuse is not subtracted from PUE.
Actual weather fields use `outdoor_` rather than catalog `outside_`; weather unit
cells are blank, with units taken from the catalog. The observed `ere` field is
populated while `energy_reuse` is blank in the selected window.

Full-file missingness, meter calibration/uncertainty and operating-history
comparability remain unresolved. Holdouts remain unassigned. Before fitting,
reserve full configuration/load cases for AAU or contiguous periods for an
ESIF-specific model. These datasets do not establish physical RD115 accuracy.
