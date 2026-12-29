# Digital Twins design optimizer

Open [Operations → Optimizer](../viz/operations.html#optimize). The public route uses `operations.html#optimize`. The planner and workload replay retain their own state. No solver, shared service or installation is needed to open the HTML locally.

## What changes the choice?

- Start at 7.5 MW and raise demand to 7.6 MW. RD110 crosses a whole-build boundary. The strip samples every 0.1 MW and shows the first feasible choice under the current objective. A color change can reflect either an integer step or a limit.
- Match 48 GB300 compute racks. One RD110 and three 027 units each provide 6,816 kW compute and 720 kW support. They differ in support count, 48 versus 72. Compare 510 m² of published IT floor with 960 m² of inferred IT floor. Capital ranges overlap. Holding a whole unit spare changes installed quantities to two and four respectively. The assumed active mix stays fixed. Network topology, measured throughput and resilience are unresolved.
- At 10.3 MW, compare normal capacity with one train reserved. The RD115 screen drops from 11,408 to 10,280 kW per copy. The published reduced Max-Q case is 50 racks × 188 kW plus networking. An aggregate three-train UPS sum alone misses this boundary.
- Choose high estimates and reduce water or source limits. Excluded designs stay visible. Select a row for its excesses. An empty feasible set is a result. The optimizer never silently relaxes constraints.

## Comparison contract v1

One candidate repeats one reference design, retaining its rack mix and equipment groups. Enumerate one through six copies and keep the smallest capacity cover. This suffices over 2–12 MW, including one entire spare. Additional copies cannot improve any objective under the stated linear assumptions. Mixed hardware, equipment substitutions, phasing, aisle optimization, common-mode failures and part-load efficiency curves are outside the search. Scaling power proportionally is a sensitivity, especially for discrete vendor operating states. No result certifies physical feasibility.

The stable join key is the published catalog ID. The page reads local scripts on demand. No writer, generated feed or price sync is required.

| Read-only input | Contract |
|---|---|
| `data/thermal-models.js` | `THERMAL_MODELS.twins[id]` with reference kind, IT boundary, IT MW, estimated PUE, capture fraction and on-site WUE endpoints in L/kWh IT |
| `data/bom.js` for RD110, otherwise `data/bom-<id>.js` | `BOM.meta` with rack count, IT capacity and twin ID (absent on RD110). Sum paired low/high USD from `cost_rollup.buckets` for racks, networking, electrical, cooling and building once. Exclude land. OneCore BOM uses a rounded 12.5 MW. |
| `supply-chain.html?twin=<id>` | Inspect pricing assumptions. The optional `#schedule` view models procurement independently. Neither procurement delay nor geography is a price multiplier. |
| `twins/<id>/design.py` and `power.json` | Review-only provenance for hall areas, equipment counts and electrical cases. The test compares rack groups and UPS ratings with local power inputs. |

Thermal and cost estimates are scenarios. Neither vendor documentation nor the arithmetic audit establishes actual sound, water, availability, operating cost, staffing or utilization. Unit counts in the noise sensitivity are outdoor cooling packages, excluding generators, transformers and all propagation. Staffing is workload arithmetic for two continuous posts and annual service hours. A shared sound or labor coefficient cannot distinguish product-specific behavior. The page lists the calculation and source for each comparison.

## Reference checks

Public inputs reviewed December 28, 2026. Manufacturer document revisions can differ. Input quality notes in the page identify proxies. No vendor files are redistributed.

- [Schneider RD110 revision 3, pp. 1–4](https://download.se.com/files?p_Doc_Ref=RD110DSR0&p_File_Name=RD110DSR3-GB300.pdf&p_enDocType=Other+technical+guide#page=4) gives rack groups, 7,536 kW and 510 m².
- [Vertiv 027, SL-80148, pp. 1–4](https://www.vertiv.com/4989b2/globalassets/documents/brochures/vertiv-reference-design-027-ds-en-na-2025-sl-80148-web.pdf#page=1) gives 2,512 kW and the 77% hall split. The 20 × 16 m hall and UPS power factor come from the twin. See [revision boundaries](twin-workflow.md).
- [Vertiv Combo 2, pp. 14–16](https://www.vertiv.com/48fafe/globalassets/shared/vertiv-megamod-coolchip-brochure.pdf#page=14) gives 5.2 MW, 32 compute racks of 72, four IT blocks, 478 m² and 87% liquid.
- [Schneider RD121 revision 0, pp. 1, 3, 9–10](https://download.se.com/files?p_Doc_Ref=RD121DS&p_File_Name=RD121DSR0-MI455X.pdf) gives 10,440 kW, 3,750 kW per train, 40 compute racks, 84% capture on compute and 6,516 ft² in the greenfield case. Reviewed PDF SHA-256 `fa2ed37f408e3654ffba5c1d035072c398abe09062e73f3e1a1018eadab5ac2d`.
- [Schneider RD115 revision 0, pp. 2–6](https://download.se.com/files?p_Doc_Ref=RD115DSR0&p_enDocType=Application+Notes#page=2) distinguishes power states and lists 5,486 ft² of IT floor. Use the [existing sharing study](twin-workflow.md) for state details.
- [Vertiv OneCore 1, p. 14](https://www.vertiv.com/4aee74/globalassets/shared/vertiv-one-core--brochure.pdf#page=14) lists 236 racks, 80 compute, 80% liquid and four paths with three required. Modeled hall area is the 24.7 × 40 m floor polygon. The train rating is inferred. The [existing transformer study](twin-workflow.md) illustrates limits beyond this UPS-only screen.

## Published inventory audit

Run `python3 -B tests/test_design_optimizer.py` for the current table. Snapshot below covers the 20 published entries, excluding four drafts. All 280 available per-receipt file checks matched SHA-256. Counts include files shared across receipts. Another 153 entries are absent external noise or integration dependencies. This is a partial audit. Six descriptions changed since the full receipts. Preserve those historical snapshots and use the current catalog for public copy.

Direct counts exactly equal the local value at the claim pointer. External targets are unavailable. Review includes wildcard, aggregated, interpretive or unequal claims with no automatic equivalence asserted. The 43 structured claims across three sites carry no measurement validation. The remaining 17 receipts record legacy inputs. Pilot coverage uses the separate [parameter inventory](model-evidence.md) and has no denominator outside its declared scope.

| Catalog ID | Hashes | External files | Direct | External claims | Review | Pilot | Description |
|---|---:|---:|---:|---:|---:|---:|---|
| gb300-nvl72-hall | 25 | 7 | 0 | 0 | 0 | 14/20 | same |
| vertiv-027 | 18 | 7 | 0 | 0 | 0 | — | same |
| amd-helios-rd121 | 18 | 7 | 0 | 0 | 0 | — | same |
| vantage-va2 | 10 | 7 | 0 | 0 | 0 | — | same |
| great-oak-aws-manassas | 12 | 8 | 0 | 0 | 0 | 4/9 | changed |
| cyrusone-chandler-az | 12 | 8 | 0 | 0 | 0 | — | changed |
| dataone-vineland | 12 | 8 | 0 | 0 | 0 | — | changed |
| marathon-granbury-tx | 12 | 8 | 0 | 0 | 0 | — | same |
| xai-southaven-colonial-hills | 12 | 8 | 0 | 0 | 0 | — | same |
| stargate-abilene-tx | 11 | 8 | 0 | 0 | 0 | — | changed |
| aws-new-carlisle-in | 11 | 8 | 0 | 0 | 0 | — | same |
| aws-salem-township-pa | 11 | 8 | 0 | 0 | 0 | — | same |
| cyrusone-aurora-il | 11 | 8 | 0 | 0 | 0 | — | same |
| dowagiac-mi | 11 | 8 | 0 | 0 | 0 | — | changed |
| schneider-rd115-rapidscale | 19 | 7 | 0 | 0 | 0 | — | same |
| vertiv-megamod-hdx-combo | 19 | 7 | 0 | 0 | 0 | — | same |
| vertiv-onecore-12p5 | 19 | 7 | 0 | 0 | 0 | — | same |
| aws-wilmington-oh | 12 | 8 | 5 | 0 | 12 | — | same |
| related-oracle-saline-mi | 12 | 8 | 4 | 0 | 7 | — | changed |
| martin-santa-clara-ca | 13 | 8 | 9 | 6 | 0 | — | same |

## Verification and next evidence

Run `python3 -B -S -m unittest discover -s tests` for the component checks including the optimizer. With Playwright and Chromium, run `node tests/check_design_optimizer.cjs` and `node tests/check_operations.cjs`. The optimizer tests exercise all seven objectives, both uncertainty cases, all three reserve policies, the matched-rack example and mobile interactions.

1. Reconcile the 19 indirect claims and six external targets against their supporting documents in the integration audit. Review catalog differences separately from asset hashes.
2. Replace equal-source and uniform service assumptions with comparable equipment sound power, duty states, service intervals and labor records. Obtain matched plant part-load curves and acceptance data before using screens for engineering decisions.
3. Replace proxy racks and plant rates with dated, scope-matched quotes. Extend throughput comparison only with matching hardware and workload measurements under the [workload energy protocol](workload-energy.md).
