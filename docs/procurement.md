# datacenterdigitaltwins · Procurement scenarios

Open [Supply chain → Schedule](../viz/supply-chain.html#schedule) offline. The page uses the existing local scripts and no remote calculation service. The same fragment works at the published supply page. No additional build outputs are needed.

The calculator represents hypothetical order packages. The reference-design selector controls BOM context and the 3D viewer. It does **not** establish a procurement schedule for any twin. The schedule always uses the GB300 rack example and an illustrative separate optics purchase. Each band represents one order, irrespective of the number of units. Confirm quantities, interfaces, lot splits, manufacturing slots, approval conditions and shipment milestones separately. No site, firm award, available capacity, actual delivery, commissioning date or measured performance is inferred.

## Try three comparisons

1. Open **New build** and select **Generator**. Its 62–82 week range trails the transformer by 23 weeks at the low end and 28 at the high end. Add 24 hypothetical weeks. The window moves from 85–110 to 86–110. At +28 the high ends tie. At +29 the generator leads at both ends, giving 91–111. This threshold comes from the model.
2. Select **IT refresh** and set GPU logic to +5, high-bandwidth memory (HBM) to +10 and packaging to +3. Parallel waits followed by packaging add 13 weeks. The quote moves from 12–16 to 25–29. Now add +22 to optics and inspect the high-end tie. These stresses are examples only.
3. Select **Powered shell** and compare the installed-plant and chiller-only views. At zero delay the standard water machine has the lowest machine rate and a later procurement window than screw or magnetic air cooling. Its installed range includes the extra plant. Switch to **New build** to see the transformer absorb the cooling difference. A lower machine price alone does not establish a cheaper installation.

## Calculation and boundaries

The inline `procurement-model` script in [the supply lab](../viz/supply-chain.html) owns the rates, week bands, scope membership and pure calculation. The electrical bands also feed the Bottlenecks table. The view maps each order to its source and any related catalog node. Catalog links illustrate the family. They do not certify interchangeability.

- Release required orders together at relative week zero. A new build uses a substation transformer, switchgear, generator, chiller, direct-to-chip coolant distribution unit (CDU), rack and optics. An existing transformer removes only that order. A powered shell assumes electrical equipment in place. An IT refresh assumes power and cooling in place. Water cooling adds a parallel factory-assembled tower order. Pumps and other auxiliaries are outside this selected-order model.
- For each endpoint, the finish is the maximum of all active order endpoints plus their respective delays. Slack is finish minus that order's shifted endpoint. Every zero-slack order drives that endpoint. The display compares paired low and high endpoints, never a probability interval. An order's isolated effect is the difference after clearing just that order's edits. Effects need not add up. A different order may take over.
- The suggested stress adds high-end slack plus one whole week to the nearest eligible competing order. The rack shortcut adds this to packaging. A custom bid is excluded. Sliders span 0–104 extra weeks each. Bid fields allow 1–520 weeks and review allows 0–520. These interface limits carry no market interpretation.
- For a rack, add `max(extra logic, extra HBM) + extra packaging` to both quoted endpoints. Logic and HBM converge at package integration. The serial packaging increment assumes an additional wait after both inputs arrive. No supplier publishes separate matched durations in these sources. Do not enter a shared constraint twice or add normal component processing to a finished-rack quote.
- An alternate generator replaces the original generator range and delay with a user-entered like-for-like low/high bid plus sequential review. Restore brings back the prior delay. Review is the only explicit extra approval time. A vendor name supplies no weeks, savings or prequalification. Edits stay in page memory. The scope menu clears them. A link to an absent order expands to new build and preserves edits. Reloading or switching twins starts over.
- The baseline uses the current scope, original generator, air screw/magnetic family and zero delays. For plant comparisons keep all edits fixed, apply the same chiller delay to each architecture and apply a tower delay only to the water option. The table compares four values per option, low and high USD per refrigeration ton and low and high weeks for all active orders. A row is Pareto if no other option is at least as good on all four and strictly better on one. The chart projects only the two high endpoints. Overlap, differing frame sizes, redundancy, water availability, loop temperatures and unpriced scope can reverse an actual choice.
- Cost is normalized to equal cooling duty. There is no implied installed tonnage. Installed rates already cover supporting plant. Neither cost basis is added to BOM or hall totals. The timeline remains a procurement comparison even when showing installed costs. A hypothetical design change assumes engineering is complete at release unless the user adds delay.

## Direct evidence and reading limits

Selected public sections reviewed 27 December 2026. Links below identify the original pages and locators. HTML table rows and the APPA PDF text were read directly. This is a dated reading record, without local copies of publisher pages. All price and time inputs are planning estimates or commercial claims. None are independently measured delivery distributions for matching orders. Different commercial endpoints and regional coverage limit comparability. No conversion to site arrival or opening date is made.

### Electrical orders

[Terrapin Construction Group, November 2026 update](https://terrapincg.com/news/switchgear-transformer-generator-lead-times-2026) describes US contractor procurement and slot data. Use the rating tables under switchgear, transformers and generators rather than broad headline ranges. These are weeks from order. The contractor also discusses delivery and separate submittal and installation time.

| Selected class | Weeks | Constraint to check |
|---|---:|---|
| Substation transformer, 25–50 MVA | 85–110 | Utility voltage and rating. Distribution equipment serves a different duty. |
| Metal-clad switchgear, 15 or 27 kV | 60–80 | Fault duty, protection and footprint. Enclosed gear has a separate range. |
| Diesel standby, 2,500–3,500 kW | 62–82 | Rating and parallel arrangement. A smaller machine changes the design. |

The configuration and sourcing recommendations in the same report suggest checking Cummins or mtu where Caterpillar is specified. The report does not supply equivalent matched vendor bids. The scenario requires the user's own timing and review assumptions. No ranking is assigned.

### Cooling

[Terrapin, 8 November 2026](https://terrapincg.com/news/data-center-chiller-cost-lead-times-2026), interactive equipment rows and 2026 pricing by architecture. Weeks run from release with approved submittals to shipment. Prices are US planning bands before freight and tax. Equipment and installed costs are alternative bases in USD per refrigeration ton.

| Order | Weeks | Machine | Installed plant |
|---|---:|---:|---:|
| Air screw or magnetic bearing, typical 350–700 tons | 24–42 | 900–1,400 | 2,200–3,600 |
| Air centrifugal, typical 1,000–2,500 tons | 36–52 | 1,100–1,700 | 2,600–3,800 |
| Standard water centrifugal, 1,000–2,000 tons | 30–52 | 550–950 | 2,800–4,800 |
| Factory-assembled tower | 14–26 | — | — |
| Direct-to-chip CDU | 16–26 | — | — |

The combined air family uses the pricing section's range, encompassing screw at 24–40 and magnetic at 26–42. Water timing uses the standard equipment row. The price family also covers larger machines, whose custom lead times can exceed 60 weeks. The model excludes those builds. [SourceBlue, Q2 2026, released 6 August](https://sourceblue.com/news-insights/q2-2026-cost-index-report) gives much broader current air and water chiller ranges of 3–49 and 12–60 weeks in its MEP table. These are a scope check only. Terrapin cites SourceBlue, so they are not independent replications.

### IT orders and dependencies

- [Strategic Supply Partners, platform comparison for mid-2026](https://strategicsupplypartners.com.au/insights/gpu-lead-times-2026) reports a 12–16 week GB300 NVL72 quote and 16–24 weeks in practice. Only the quote enters the calculation. This is a reseller account without a disclosed matching sample, independent audit, US-specific series or precise logistics boundary for the longer range.
- [Vitex release, 4 March 2026](https://www.einpresswire.com/article/897499719/vitex-llc-launches-800g-and-1-6t-optical-transceiver-and-cable-portfolio-for-ai-data-centers), launch and company description. The 4–7 week claim covers 800G OSFP DR8 shipping. Vitex describes manufacturing in Taiwan and US engineering. This order represents a separate compatible network assumed for the example. It does not price or qualify the catalog's DR4/SR4 or 1.6T links. Confirm port, lane mapping, connector, fiber, reach and interoperability.
- [TSMC CoWoS, technology descriptions S, R and L](https://3dfabric.tsmc.com/english/dedicatedFoundry/technology/cowos.htm), undated, explains logic and memory integration. [NVIDIA FY2026 Form 10-K, Item 1 manufacturing discussion](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) describes CoWoS, memory purchases from SK hynix, Micron and Samsung, and a largely Asian supply chain expanding into the US and Latin America. Neither proves exact rack routing, a substitute stack qualification, allocated capacity or independent lead durations.

### Geographic and buyer context

[Wood Mackenzie, 13 August 2025, root causes](https://www.woodmac.com/news/opinion/transformer-troubles-manufacturing-and-policy-constraints-hit-us-transformer-supply/) estimates imports at 80% of US power transformer supply and 50% of distribution supply. Domestic remainders are arithmetic complements. [APPA, October 2022 survey summary, page 1](https://www.publicpower.org/system/files/documents/2022%20Public%20Power%20Distribution%20Transformer%20Demand%20Survey%20Summary%20PUBLIC.pdf#page=1) reports 95 responding utilities and a roughly 12-month mean for distribution transformers in 2022. This is historical buyer testimony for a different class. Neither observation adjusts a lead time. Corporate headquarters, manufacturing geography and shipment origin are distinct.

## Reproduction

Run `python3 -B -S -m unittest discover -s tests -p test_procurement.py` with Node available. Run `node tests/check_supply_chain.cjs` with Playwright and Chrome available. The latter also supports `CHROME_PATH` and `SC_SINGLE_PROCESS=1`. It checks offline navigation, responsive controls, the root-level asset mapping, and interactions with the existing lab. Browser and arithmetic checks establish software behavior only.
