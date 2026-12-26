# Site records and construction history

The twin viewer’s **Site records & history** button opens a dossier in the same page. Reference designs explain that parcel records do not apply. The research queue is a small secondary link in the viewer and homepage footer.

## File ownership

- `research/site-records/<twin>.json`: reviewed, authored records. Keep one event per entry; use categories zoning, air, water, power and compliance. Every category also has an explicit coverage gap. `status` describes the document/event, never overall site compliance. Preserve authority, URL, document date (null if unknown), access date, scope, locator, evidence type and model implication. Distinguish an application, issued permit, condition, inspection finding, allegation, appeal and final disposition. A company release about a contract is not its executed text.
- `research/site-history/<twin>/manifest.json`: selected satellite observations and common georeferenced crop. Adjacent STAC item JSON files freeze provider metadata. Acquisition and retrieval dates are separate. Do not infer operation from roof completion.
- `data/imagery/<twin>/*.jpg`: derived, north-up Sentinel-2 crops, 10 m sampling, same bounds across dates. These are scientific data derivatives, not generated illustrations. No aesthetic enhancement or invented construction phases.
- `research/datasets/*.json`: reviewed data extracts for modeling research. Coal City separates pre-construction L90 background summaries from consultant equipment model inputs. Null means missing, not zero.
- `data/site-records.json`: generated public bundle. Never edit directly.
- `viewer/site-records.js`: lazy-loaded records dialog and date comparison. `tools/research_page.py` renders the existing Markdown queue so there is one project list.

## Repeatable acquisition and publication

Use a dedicated environment. This run used rasterio 1.4.3 and Pillow 11.3.0; each imagery manifest records actual runtime versions. The normal website build needs only the existing Pillow dependency.

```sh
python3 -m venv .venv-imagery
.venv-imagery/bin/pip install -r requirements-imagery.txt
.venv-imagery/bin/python tools/site_history.py discover all --years 2019 2022 2024 2026 --as-of 2026-12-01
.venv-imagery/bin/python tools/site_history.py render all
```

Discovery queries Element 84 Earth Search’s `sentinel-2-l2a` collection for May–September, follows pagination, sorts candidates by tile cloud percentage then newest date and item ID, and tests the 20 lowest-cloud candidates. Reject crops with over 3% scene-classification cloud, shadow, snow, saturated/no-data pixels. A missing acceptable observation becomes a gap. Neither tile-level cloud percentages nor SCL alone guarantee clear imagery.

Visually inspect every crop, confirming location/coverage, cloud/shadow contamination and comparable extents. Set each accepted frame’s `review` to `context-reviewed`. Record problems and choose a better observation when necessary. `render` reuses the frozen selection; `discover` intentionally refreshes it and resets review. Byte hashes identify exact published image files; versioned inputs and runtime aid reproducibility but remote asset availability is external.

```sh
python3 tools/site_records.py
python3 tools/site_records.py --check
python3 tools/build_site.py dist/review
python3 tools/check_scripts.py dist/review
```

The site build checks record metadata, category gaps, reviewed imagery, acquisition dates and image hashes before deleting its output directory. It does not perform network research or infer compliance. Fetching a new source does not update the acoustic model automatically: adjudicate equipment/phase changes and use `twin_workflow.py` to rebuild affected models separately. Model receipts hash the tools each build runs or imports, so changing one of those invalidates the receipts that depend on it; rerun the recorded build rather than refreshing hashes without executing it.

## Limits and next acquisition

The December 1 inventory covers all 13 published real-site twins, with four satellite observations per site. It is an incomplete public-record collection, not a certification or exhaustive legal dossier. Older active campuses may predate the 2019 image. Request archival NAIP/local aerials and survey plans for earlier construction or equipment detail. Images are not automatically aligned to the schematic, sometimes rotated twin geometry; the panel shows geographic north-up context with the twin origin at the center.

Prioritize executed utility agreements and amendments, parcel/permit-to-building mapping, inspection closeouts, appellate outcomes and dated equipment schedules. Saline’s water obligations, its conditional power-contract approval and appeal, Salem’s regional PPA, and Southaven’s construction permit coverage illustrate distinct record types. Absence of a contract in this collection is not evidence that no agreement exists.
