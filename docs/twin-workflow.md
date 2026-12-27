# Creating and rebuilding a twin

Run these commands in the **source** repository (`datacentermodeling`), not the generated public-site checkout. The workflow is offline after evidence acquisition. It orders existing builders; it does not infer equipment from a press release or turn missing data into engineering facts.

## One catalog

`twins/catalog.json` is the ordered inventory. It owns the id, public title, viewer title, description, kind, builder and publication flag. `tools/build_site.py` reads it directly. `twins/index.js` is a generated compatibility file for the disk-based viewer.

```sh
python3 tools/twin_workflow.py list
python3 tools/twin_workflow.py registry
python3 tools/twin_workflow.py registry --check
python3 tools/audit_twins.py
```

Draft catalog entries have `published: false`; they do not appear in the viewer or site gallery. This flag is an inventory control, not a security boundary. Existing site packaging copies shared data files, so do not put private research into public data bundles.

## Start from evidence

```sh
python3 tools/twin_workflow.py init example-campus --kind real-site --title 'Example campus'
python3 tools/twin_workflow.py init example-reference --kind reference --title 'Example reference design'
```

Initialization refuses existing ids/directories. It creates an unpublished catalog entry and `evidence.json`. A real-site draft gets `site.json` with unknown fields left null. A reference draft gets a design script that stops until implemented. No physical model is fabricated by initialization.

For a real site, acquire and review `osm_geom.json`, imagery, permits and equipment schedules. The existing acquisition command is **separate** because remote data changes:

```sh
python3 tools/realsite.py fetch example-campus LAT LON HALF_SIZE_METRES
```

Archive acquisition dates and source versions. Select the actual campus buildings in `site.json`; verify coordinates, rotation and nearby homes. Zero equipment means a supported absence, not “unknown”. Record omitted equipment and operating phases. For a reference design, implement `design.py` using `twinlib.py`, `blocks.py` and, where appropriate, `prefab.py`; add `power.json`, `noise.json`, and `bom.json`. RD110 uses the shared BOM builder instead of a per-twin BOM map.

### Evidence format

`evidence.json` version 1 keeps source confidence separate from physical validation. Set `status: ready` only after reviewing the inputs. It means ready to build, not validated against measurements.

```json
{
  "schema_version": 1,
  "twin": "example-campus",
  "status": "ready",
  "purpose": "Outdoor noise screening for the documented operating phase",
  "limitations": ["No measured site sound spectrum; no terrain model"],
  "sources": [{
    "id": "permit", "title": "Equipment schedule, revision 2",
    "url": "https://example.org/permit", "accessed": "2026-11-30", "primary": true
  }],
  "claims": [{
    "parameter": "roof_units.count", "target": "twins/example-campus/site.json",
    "locator": "/roof_units/count", "value": 24, "unit": "units",
    "confidence": "confirmed", "source_ids": ["permit"], "source_locator": "Table 3",
    "rationale": "Permitted count, not proof all units are installed or operating",
    "uncertainty": "Installed and simultaneously operating counts unknown",
    "validation": "not-validated"
  }]
}
```

The example URL and count are illustrative. Replace them with actual evidence. Claims need a parameter, existing input target, input locator, value, unit, rationale, uncertainty and validation state. Confirmed/reported claims need sources and a page/table/section. Confirmed additionally requires a primary source. Estimates may have no source but must explain the derivation and uncertainty. Validation states are `not-validated`, `independent-model`, or `measurement`. A source naming a product does not confirm its sound spectrum, installed quantity or geometry.

The additive [parameter-evidence and observation pilot](model-evidence.md) records selected governing inputs, explicit unknowns and dated noise reports in a separate public bundle. Its coverage/eligibility checks do not change this version-1 build contract or upgrade physical validation.

The checker validates the **record structure**. It does not read the document, confirm a quoted value, resolve every locator, or guarantee that every parameter has a claim. Review coverage explicitly; do not use passing checks as evidence of engineering accuracy.

## Build in dependency order

```sh
python3 tools/twin_workflow.py plan example-reference --python .venv/bin/python
python3 tools/twin_workflow.py build example-reference --python .venv/bin/python
python3 tools/twin_workflow.py check example-reference --strict
```

Reference order: geometry and counts → derived BOM → power study → geometry again to embed current BOM/power → noise → consistency and page-script checks. Real-site order: geometry plus generated noise configuration → noise → site checks → consistency and page-script checks. `builder: realsite` also replaces the old one-line design wrappers. Vantage VA2 still has a custom design builder.

Use `--through geometry` for geometry-only work; its receipt never certifies study freshness. Power studies need the pinned environment in `requirements.lock`; the script defaults to the project `.venv` (or the main checkout's `.venv` from a worktree), falls back to its own interpreter, and refuses to start a build whose power step cannot import pandapower. Full noise runs can take substantial time. A failed subprocess stops the pipeline and no successful build receipt is retained for that stage. Outputs may be partially rebuilt; rerun successfully before publishing.

Published legacy twins can be rebuilt using `--allow-legacy` while their evidence is migrated. This applies **only** to published entries without evidence.json; it cannot bypass a draft or an invalid evidence record. No existing scientific provenance is invented during migration.

Each successful build records SHA-256 input/output hashes, the catalog entry and Python version in `twins/<id>/out/build-geometry.json` or `build-full.json`. No timestamp is included. `check` catches changed inputs even when counts and XY positions remain unchanged. It also catches output edits/deletions. A missing receipt is unverified, not fresh; `--strict` fails on missing receipts or evidence. Tools are included by dependency: the scripts a build runs and every `tools/*.py` they import, directly or indirectly. Editing `noise.py` or `twinlib.py` therefore invalidates every twin, `realsite.py` the real sites, and an unrelated checker none. The record also stores the build's steps (the commands `plan` prints), so changing what a build runs makes it stale; records written before 2026-12-07 have no steps and skip that comparison. This is a reproducibility check, not a guarantee of byte-identical solvers across platforms or package versions.

## Review and package

After changing real-site results, explicitly regenerate the national comparison from its frozen input snapshot, then check all sites:

```sh
python3 tools/screen_national.py
python3 tools/site_check.py all
python3 tools/validate_data.py
python3 tools/check_scripts.py .
python3 tools/audit_twins.py
```

The per-twin pipeline intentionally does not rebuild the nationwide result. Its site-check may therefore show a comparison with the previous national result until the commands above run. `screen_national.py` still derives a source date from an input file's mtime; archive that provenance before making a byte-reproducibility claim about the national output.

When the new model and its limitations are reviewed, set its catalog entry to published and run `registry`. Render with `node tools/render.mjs <id>`, then build into a dedicated disposable output directory:

```sh
python3 tools/build_site.py dist/review
python3 tools/check_scripts.py dist/review
python tools/smoke_site.py dist/review --output /tmp/twin-browser-check
```

The site builder requires a current full-build receipt for every published twin before it cleans the output directory. Missing receipts and changed inputs/outputs stop packaging; missing legacy evidence remains an explicit warning in the twin checks. Never point the builder at the source repository or a directory containing unrelated files.

The browser check uses the optional `requirements-browser.txt` and Chrome/Chromium (`CHROME_PATH` can select an executable). It serves the exact generated directory locally and checks phone/tablet/desktop widths, light/dark preferences, all published viewers and noise studies, noise/confidence controls, selection of homes, and BOM search. Screenshots and a JSON result log go to the output directory. Inspect the power case, assumptions, links and downloads as well. Publication remains a separate deployment step.

For viewer resource caching, context recovery, and screening-worker regressions, run
`python tools/check_performance.py dist/review --output /tmp/twin-performance-check`.
The viewer keeps its drawing buffer only for `capture=1`, `test=1`, or `ui=0`;
screenshot and render tools supply these flags. Ordinary viewing uses a 2048-pixel
shadow map, while capture/test mode uses 4096. Shadows are fitted to visible opaque
geometry and updated when layers change, not when the camera or colours change.
Screening readiness is exposed as `window.__screenerReady` (latest result rendered)
and `window.__screenerPending` (an input change is debouncing or calculating).

## File hierarchy and ownership

| Location | Owner / purpose | Edit directly? |
|---|---|---|
| `twins/catalog.json` | Shared inventory and publication metadata | Yes |
| `twins/<id>/design.py`, `site.json`, `power.json`, `bom.json`, `evidence.json` | Per-twin authored inputs | Yes |
| `twins/<id>/osm_geom.json` | Frozen acquired geometry | Replace with an explicitly reviewed acquisition |
| `twins/<id>/noise.json` | Reference/custom design input; **generated** for realsite builder | Check builder first |
| `twins/<id>/out/` | Scene, exports, counts, build receipts | Rebuild |
| `data/bom*.{json,js}`, `loadflow-*.json`, `noise-*.js` | Generated model results | Rebuild |
| Other `data/` files | Mixed shared catalogs / authored inputs / generated bundles | Read the generating tool; not all data is disposable |
| `research/raw/` | Acquired evidence, extracts and older working notes | Preserve sources and dates |
| `research/adjudicated/` | Reviewed decisions and executable correction patches | Yes, with evidence |
| `research/validation/` | Check outputs and audit evidence | Regenerate or add dated reports |
| `research/queues/` | Prioritized data acquisition and experiments | Yes |
| `renders/` | Generated images and videos | Re-render |
| `viewer/`, `viz/` | Authored web UI | Yes |
| `dist/` inside the canonical project | Generated publication artifacts | Rebuild |
| `docs/`, `tests/`, `skills/` | Maintained workflow, behavior checks and agent instructions | Yes |

Avoid moving the large legacy research/export directories in one change: their relative paths are used by builders. Next useful migration is per-parameter evidence for the existing twins, followed by a dedicated shared-input directory and dependency-specific receipts. Those are queued separately from this additive workflow.

## RD115 IT UPS load sharing

Open `viewer/index.html?twin=schneider-rd115-rapidscale` and expand **IT UPS load sharing** in Model details. This viewer-only sensitivity leaves the balanced power cases, 3D colours, cooling and battery results unchanged.

Source checked 2026-12-27 — Schneider Electric, *RapidScale Modular Data Center Reference Design 115*, RD115 revision 0, document reference RD115DSR0, pp. 2–3. The reviewed PDF had SHA-256 `41fd879bc4f17e5868395e9201ead9cd692e862421a05ab36210c147d5ade9d0`. Page 2 supplies the operating states, networking load and estimated MaxLPS point. Page 3 gives the IT train ratings. The source file is excluded from this repository.

The viewer reads the curtailed and all-active Max-Q and Max-P counts from the generated power cases. It excludes the uncurtailed train-loss counterexample. MaxLPS adds a comparison at approximately 156 kW per AI rack with all 56 active. The source specifies a three-train minimum. The four-train MaxLPS split is hypothetical.

For total IT load `P` (AI plus all networking), `n` active IT trains and fractional excess `s` above equal sharing, the busiest UPS train supplies `H = (1+s)P/n` kW. Each other train supplies `(P-H)/(n-1)` kW. The first train reaches its nominal output rating `R` at `s = nR/P - 1`. For three trains at Max-Q, 10% excess means 3,769.3 kW on one train despite 970 kW of aggregate spare output. The illustrative range has no probability attached. Actual sharing, wiring constraints, transient overload behaviour and operating margins remain unknown.

Run `python3 -S -m unittest discover -s tests -p test_rd115_sharing.py` for the numerical sweep and scene checks. With Node Playwright and Chrome available, run `node tests/check_rd115_sharing.cjs` for the local viewer.

## Vertiv #027 pod heat split

Open **Model details → Pod heat split** in `viewer/index.html?twin=vertiv-027`. This viewer-only comparison holds one of two pods at nominal IT load, independent of the Energy model controls and power cases.

Source checked 2026-12-27 — Vertiv, *Vertiv 360AI – High Density Reference Design for AI*, AI Reference Design #027, SL-80148. The twin uses the 04/25 issue, thermal option 1. Page 1 gives the 77% liquid and 23% air split. The 08/25 issue gives the same nominal pod load on p. 1, 968 kW liquid and 288 kW air in the pod diagram on pp. 2–3, and the rack mix on p. 4. Use those design heat figures as a separate comparison only. Equipment revisions stay outside the twin. The diagram implies 77.07% liquid, so using the rounded 77% would understate the diagram's liquid duty by 0.88 kW per pod. The August figures were checked against indexed publisher text; a fresh request to the August URL served the April issue, so the original August PDF bytes are unverified. Neither source file is included.

The scene and `twins/vertiv-027/power.json` give 8 × 142 = 1,136 kW compute and 12 × 10 = 120 kW support per pod. This agrees with the normal case in `data/loadflow-vertiv-027.json` (4 × 628 kW IT across two pods). Exclude the separate 155 kW peak case. The 0.85 liquid fraction in `data/thermal-models.js` has no rack scope. As a sensitivity, assign it to compute and vary the support fraction `s` from 0 to 1. Assume steady state with all IT power becoming heat inside the boundary.

- Liquid heat is `0.85 × 1136 + 120s` kW. Air takes the balance of 1,256 kW.
- Air-only support leaves 290.4 kW to air. Applying 85% across both groups leaves 188.4 kW, shifting 102 kW per pod between cooling paths without changing IT load.
- Matching the diagram requires a compute fraction of `(968 − 120s) / 1136`. Both 85.21% compute with air-only support (rounded) and 85% compute with 2% support fit the aggregate. The split by rack group remains undetermined.

The slider spans mathematical bounds. Actual routing, achievable capture and auxiliary loads are unknown. These are heat duties in kW. No cooling electricity, energy savings, capacity margin or measured performance follows from this balance alone.

Run `node tests/check_vertiv_pod_heat.cjs` with Node Playwright and Chrome to check the existing scene, normal case, input guards and all 101 slider settings on desktop and mobile layouts.

## Workload-energy research

Use [the workload-energy workflow](workload-energy.md) for PowerX acquisition and offline replay. Research bundles and extracts are separate from twin inputs. A benchmark GPU-energy coefficient does not replace provisioned capacity, rack power or facility energy without matched boundaries and held-out validation. Promote supported inputs explicitly into the twin evidence and build dependency set before model use.


## Cooling and water publication bundle

When publishing another catalog entry, add an explicit capacity boundary in `tools/physics.py` rather than accepting a generic IT load. Distinguish facility/contract capacity from IT capacity; label any PUE-based inference, design sensitivity and unknown annual grid/onsite supply share. Keep cooling water separate from electricity-generation water. The thermal bundle must cover exactly the published catalog.

To regenerate only that bundle after an adjudicated capacity or catalog change, without rebuilding the independent RD110 POD asset:

```sh
python3 - <<'PYTHON'
import sys
sys.path.insert(0, 'tools')
import physics
physics.write_js(physics.ROOT / 'data/thermal-models.js', 'THERMAL_MODELS', physics.build_thermal_models())
PYTHON
```

`python3 tools/physics.py` regenerates both thermal and POD data and needs the scientific Python environment. Run the thermal-boundary tests and the physics/POD checks after changing the corresponding inputs. Internal heat balance and surrogate reconstruction checks do not establish agreement with a measured operating facility.
