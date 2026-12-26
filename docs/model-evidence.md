# Parameter evidence and dated observations

`research/evidence/model-evidence.json` is an additive, offline pilot inventory.
It does not replace `twins/<id>/evidence.json` version 1, change build readiness,
modify solver inputs, or invalidate existing solver receipts. The authored
observations are in `research/observations/noise.json`; the older
`research/datasets/measured-noise-readings.json` and `data/measured_evidence.js`
remain compatible and unchanged.

Run:

```sh
python3 tools/model_evidence.py
python3 tools/model_evidence.py --check
python3 tools/model_evidence.py --diagnostics
python3 -m unittest discover -s tests -p 'test_model_evidence.py'
```

The first command publishes `data/model-evidence.json`; `--check` rejects malformed
records and stale output without rewriting it. `--diagnostics` prints coverage and
eligibility without writing. No network requests or simulation runs occur. Site
packaging calls `model_evidence.check(root)` before cleaning its output directory.
A failed schema, reference, input locator or freshness check must stop packaging.
The publisher includes catalog entries with an explicit `not-migrated` status
when no parameter inventory exists; an unknown denominator is `null`, never zero.
Draft catalog entries are also labeled with unknown evidence, not promoted.

Machine-readable contracts are
[`parameter-evidence.schema.json`](../schemas/parameter-evidence.schema.json),
[`noise-observations.schema.json`](../schemas/noise-observations.schema.json) and
[`model-evidence-bundle.schema.json`](../schemas/model-evidence-bundle.schema.json).
They describe structure. The stdlib checker additionally enforces local paths,
source references and uniqueness, primary-source review, finite values, resolved
input values, legacy observation identity and computed diagnostics. Schema success
is not verification of a source document's truth or a model's engineering accuracy.

Source access dates remain null when the legacy record supplies only an input-check
date; these dates are not invented or equated with acquisition dates.

Each parameter has a unit, source references with locators, scope, phase, status,
rationale, uncertainty and separate validation state. `confirmed` requires a
reviewed primary source. `reported` requires a source. `estimate` records an
assumption/derivation and uncertainty. `unknown` requires a `null` physical value;
empty strings, the string `unknown`, nonfinite numbers and booleans cannot be
numeric values. A known modeled assumption can be recorded separately as
`model_value`, with an input target; it does not fill an unknown physical value.
A target is either a precise JSON pointer or a literal Python `P = dict(...)`
parameter. The checker reads Python with `ast`, never executes it, and honors an
existing `params.json` override. It compares values, so input drift is detected.
These targets are selected pilot inputs, not inferred coverage of all model code.

The denominator is the explicit `required_parameters` list for that pilot. A
parameter counts as documented only with non-unknown evidence; an unknown claim
remains in `uncovered_parameters`. The status always says `pilot`, including when
every declared parameter is documented. Unlisted inputs and excluded subsystems
are described by `inventory_scope` and `limitations`, not silently counted as
complete. Current pilots cover RD110/GB300 governing rack, power and cooling
parameters plus Great Oak roof-fan and height assumptions. RD110 is a reference
design; its vendor design temperatures/capacities are not operating measurements.

Observation kinds distinguish `calibrated-measurement`, `resident-report`,
`resident-phone`, `independent-model` and `model-output`. The five migrated legacy
readings retain their complete prose/date/distance, original type and model flag.
Resident readings are not promoted to calibrated measurements, and the independent
model remains a model. Prose ranges and mixed pre/post-retrofit readings have
`value.numeric: null`; no midpoint, pseudo measurement or residual is manufactured.
Unknown metric weighting, averaging window, exact receiver, calibration and
operating state remain null. The Great Oak legacy payload labels A-weighting, but
the archived research explicitly says weighting/location of the reported 65-to-50
figure were not established; its structured weighting therefore remains unknown.
The legacy description remains available for provenance.

Eligibility reports every missing comparability prerequisite. Distance alone is
not a receptor match. New observations use `legacy: null`; a calibrated numeric field observation
requires an exact start date, reviewed primary measurement source, instrument,
calibration and method. This version intentionally accepts
no frozen comparison (`comparison` must be null); a future reviewed matched-study
schema must specify output identity, time/phase, metric, receptor and operating
boundaries before numerical comparison or validation is enabled. The type names
reserve those distinctions without claiming such data exist. All current records
are ineligible; no twin's physical validation state is upgraded.

The UI component `viz/evidence-view.js` attaches to
`<details data-model-evidence data-source="../data/model-evidence.json">` and fetches
only after opening. It chooses the `?twin=` query parameter (or `data-twin`),
displays source locators, confidence, scope, uncertainties and comparison blockers,
and inserts all source material using DOM text APIs. The component's default
source works from the viewer directory; root noise pages pass
`data-source="data/model-evidence.json"`.


Legacy acoustic provenance has a separate publication erratum: `tools/publish_noise.py` corrects the inherited frequency-spectra row before compression, preserving every numerical result. The raw solver artifacts remain tied to their reproducibility receipts; their shared catalogue wording is not site-specific measurement evidence. The noise UI applies the same conservative disclosure when serving source files. The next shared-solver rebuild should correct the emitter itself. National comparisons retain resident reports and independent studies as context; they are excluded from numeric field-validation claims until observation metadata establishes comparability.


RD115 annual energy evidence is exposed separately in `annual_pue_design` in the
thermal bundle. Schneider RD115DSR0 page 1 gives climate-specific annualized Max-Q
PUE ratios (San Francisco 1.12, Dallas 1.13). Their source ID, page and archived
extract are retained; these are vendor reference-design values, not measured site
performance. The source does not provide the IT load schedule or weather year,
so annual IT/facility energy stays null. The interactive 1.10 base PUE and current-load
annual water extrapolation remain generic screening assumptions and do not inherit
vendor calibration. These additive records do not increase the parameter pilot's
coverage or change physical-validation status. The R4 queue links the independently
researched ESIF operational dataset candidate and its unresolved qualification gates.
