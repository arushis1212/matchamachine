# Build 04A · independent measuring station

Use this station to find the real loads, pouring error and retained powder before machining mounts. The first build uses complete instruments on a level bench. Nothing runs the auger, raises a whisk or switches heater power. The separate manual kettle is optional. Keep the hot station physically separate from every machine prototype and balance. The [automatic design](../DESIGN.md) remains under review.

## What to obtain

US equipment and US dollars are assumed because the existing project uses US listings. Confirm the exact local voltage, plug, approvals and model on receipt. These are listing snapshots on 26 December 2026 UTC. No order, stock reservation, vendor approval or quotation has been made. See the [parts CSV](bench.csv) for exact ordering links and pack units.

| Ref | Buy or borrow | Use | Listed USD |
|---|---|---|---:|
| B01 | [A&D EJ-123](https://www.dscbalances.com/products/a-d-ej-123-ej-series-compact-balance) | 120 g capacity, 0.001 g division, Ø110 mm pan. Only the light dry receiver goes on it. | 393.75 |
| B02 | [A&D EJ-1202](https://www.dscbalances.com/products/a-d-ej-1202-ej-newton-series-portable-balances) | 1,200 g capacity, 0.01 g division, 127 × 140 mm pan. For the cup, empty parts and cold delivery tests. | 462.50 |
| B03 | [Heathrow Scientific HS14251B](https://www.heathrowscientific.com/hexagonal-weighing-boats/) | 46 mL dry boat, 64 × 51 × 20 mm. Its 81.8 mm diagonal fits the round pan. Check door access, static and tare. | Check pack price |
| B04 | [Corning PYREX 1000-150](https://ecatalog.corning.com/life-sciences/b2b/SEA/en/General-Labware/Beakers/Beakers%2C-Glass/PYREX%C2%AE-Beakers%2C-Low-Form%2C-Double-Scale%2C-Graduated/p/1000-150) | 150 mL laboratory beaker, about Ø57 × 86 mm. Use mass for the cold surrogate, not its scale markings. | Check pack price |
| B05 | [Fellow Stagg EKG Pro 1222PRO-MB-US](https://www.bestbuy.com/product/fellow-stagg-ekg-pro-matte-black/6524431) | Optional intact US variable-temperature kettle, matte black. | 179.95 |
| B06 | [ThermoWorks Thermapen NANO THS-236-447](https://www.thermoworks.com/products/thermapen-nano) | Optional independent spot reading in a separate suitable vessel. This cannot validate the full stream or a 100 ms channel. | 119.00 |

The two scale listings total **$856.25**. Including both optional instruments gives **$1,155.20** before receivers, an appropriate traceable mass set, instrument calibration, shipping and tax. Borrowing calibrated instruments is reasonable. If a lab already has one suitable balance it can be used for separate screening runs, with uncertainty recorded. Do not count that as two independent installed channels. A 1 mg display does not guarantee 1 mg accuracy.

## Set up the unpowered tests

1. Use a stable, level, dry bench away from vibration and drafts. Reserve separate 300 × 350 mm spaces for B01 and B02. Leave the top and rear open. Retain manufacturer feet and shielding and level each instrument individually. Check the [EJ-123 manual](https://www.aandd.jp/products/manual/balances/ej1mg_manual.pdf) and [EJ family manual](https://www.aandd.jp/products/manual/balances/ej.pdf) for the supplied revision, acclimation, calibration, pan and environmental limits. Confirm receiver fit with the shield closed. Record serial numbers and certificates privately.
2. Verify each instrument with traceable masses near its intended gross load and across the changes of interest. Record gross readings, repeatability and uncertainty. Include every permanent support when checking load capacity, even after zeroing. Use a different reference instrument to evaluate any installed scale. Reject an over-range or unstable record.
3. For an inert dry transfer, weigh an empty boat on B01 and again with about 2 g added. Transfer over a separate catch tray, then reweigh the boat. Independently weigh the receiving vessel before and after. Difference between transferred and collected mass includes residue, loss and measurement error. Exclude the balance pan from the pour path. Preserve rejected attempts.
4. For water, take the dry exterior of the empty B04 to B02. Remove it, add room-temperature water over a catch tray and weigh it again with the outside dry. Repeat at the 60 g delivery and 80 g charge targets. Do not pour over a balance. Inspect and stop on spills. Store records separately from simulator output.
5. Weigh the actual cup including both grips, the complete dry assembly and the cold empty water module separately. Check each against the [supported loads](../../cad/loads.md). Never suspend or balance an oversized assembly on a small pan. Use a suitable larger platform if needed. The 222 g and 900 g simulator cases illustrate rejection. Confirm the intended carrier and calibrate the fixture before changing thresholds.
6. Retain each trial in the [measurement log](measurements.csv) using the [field definitions and checker](../../tools/bench/README.md). A receiver-only test cannot establish the installed-scale 0.03 g allowance or approve automatic use. Follow [the formal test plan](../BENCH.md) and its [independent measurement checks](../../tools/metrology/README.md) for that decision. Keep lab ware and test media out of food service.

## Separate hot reference

The manufacturer's [US safety manual, device model and minimum fill](https://cdn.shopify.com/s/files/1/0057/6235/1219/files/FELLOW_StaggEKGPro_StudioEdition_SafetyManual_V1_Use.pdf?v=1664570631) identifies the regular Pro as **EP20AAUS**, 110–120 V AC, 50–60 Hz, 1,000–1,200 W, 282 × 172 × 196 mm with base and 0.9 L maximum. Confirm the nameplate against the manual for the delivered unit. The retailer code is separate from the regulatory model. The [product family page](https://fellowproducts.com/products/stagg-ekg-electric-pour-over-kettle) spans multiple finishes and editions. The manual lists 1,250 g for Pro and 1,400 g for Studio. Neither belongs on B02 even empty.

The 80 °C target is within the published 40–100 °C range. The manual requires **at least 333 mL** and adherence to its fill marks. A 60 g serving or 80 g batch is too little to heat by itself. A separate 500 mL charge leaves margin for one reference pour. Operate the intact appliance only as directed with its own base, lid and controls. Keep scheduling off. Never add a hose, probe, remote switch, fixture or tea to the kettle. Use a separate, stable, suitable receiving vessel on a dry heat-resistant surface. Steam and recently heated water can burn. Do not pour into this prototype, into hand-held containers, or onto the scales.

Log setpoint, time after ready and measured temperature in the separate receiver as different values. The [thermometer specification](https://www.thermoworks.com/products/thermapen-nano) lists ±0.3 °C accuracy and 0.4 s response. Verify the delivered certificate and adequate immersion. A spot reading in the receiver establishes neither the temperature of the first and last drops nor compliance with the 78–82 °C stream band. A separate instrumented lab trial remains necessary.

This route avoids modifying a mains appliance. It sacrifices automatic heating and dispensing for this build. No certification of the kettle extends to the matcha machine.
