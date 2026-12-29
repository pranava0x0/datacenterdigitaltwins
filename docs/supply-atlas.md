# Data center supply atlas

Open [the atlas](../viz/supply-atlas.html) directly or follow **The lab → Supply atlas** on the integrated site. Select **US** for domestic locations. A numbered group opens its matching records. Select a record to see the evidence, project stage and related components. Reset restores the full view.

The [SIA ecosystem map](https://www.semiconductors.org/ecosystem/) organizes industry locations by function. The [Atlas of Economic Complexity](https://atlas.hks.harvard.edu/about/) compares products and trade across time and geography. This atlas links those two questions to equipment in a reference design. The source register lists the evidence for each claim. Map geometry uses public-domain [Natural Earth](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/) country and state outlines at 1:110m with rounded exterior rings.

## Read-only interface, version 1

- The static page reads [the evidence index](../data/supply-atlas.js) as `window.SUPPLY_ATLAS`. Source keys resolve to an HTTPS URL, publisher, document description and publication date, version or data period. Undated vendor listings establish capability only. The review date applies to this snapshot.
- Link from a twin with `supply-atlas.html?twin=gb300-nvl72-hall#bom`. Add `?part=power-shelf-33kw` after the fragment name for the tree. Keys match the [shared dependency graph](../data/supply_chain.js) and the [base bill of materials](../data/bom.js) or the corresponding per-design catalog. No writer or model output changes are required.
- `#map?region=US&site=greensboro` opens a named location. Site IDs are stable. Coordinates approximate a city or industrial area. Dashed connections in `flows` require explicit origin and processing evidence. They omit shipping routes, volumes and undocumented intermediaries.
- `#constraints` maps only evidence with an explicit study area. National and regional markers are representative points. Industry benchmarks with no geographic assignment stay off the map. Queue requests, historic disruptions, recovery updates, policy conditions and market concentration have different implications.
- `#markets` lists a denominator and reporting periods per series. Each supplier or origin has one value per period in the same order as the source keys. A range spans observed quarters. National import origins can include intermediaries. They cannot identify the producer or the supplier mix inside a rack.
- `#links` shows the scope of a named relationship. A planned purchase, qualification, contract, public filing and installed equipment have different evidence. A company-level relationship cannot be assigned to a particular plant without a plant disclosure.
- `#products` links interface or vendor examples to related catalog families. Design specs cite facility documents separately from rack references. A part row can override the design source with a fourth field. Preserve unknown selections and quantities, including alternatives and comparisons to the GB300 template.
- `context` links a component ID to a named example and source. A published capability, specification or installation does not validate the estimated quantity in another design. A component can have multiple examples.

Run `python3 -S -m unittest discover -s tests -p test_supply_atlas.py` for joins, evidence fields and JavaScript syntax. The coordinator exercises the published links and controls at phone and desktop sizes.
