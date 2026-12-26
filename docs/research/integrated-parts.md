# Integrated heater and protection candidates

Supplier review, 26 December 2026. **Keep integrated heating on hold.** A single 100 W Thermo TECH 3326107 falls short even on the ideal time estimate below. The [two-film experiment](../prototype/HEAT-TEST.md) tested two 75 W 3326100 heaters on a 110 mm square floor. All 32 nominal cases failed. These are catalog parts with nominal DC data. No assembly has demonstrated adequate thermal coupling, fault protection, cleanability or delivery. No suppliers were contacted and no orders placed.

## Which heaters fit?

| Dry-side candidate | Evidence and commercial status | Consequence |
|---|---|---|
| **One 3326107** | [thermo item sheet, Conrad 1594217](https://asset.conrad.com/media10/add/160267/c1/-/gl/001594217DS01/tehnicni-podatki-1594217-thermo-tech-silikon-grelna-folija-samolepilna-24-vdc-24-vac-100-w-vrsta-zascite-ipx7-d-x-s-100-mm-x-100-mm.pdf#page=1) gives 100 × 100 mm, 24 V AC or DC, 100 W ±10%. [Rapid 07-6945](https://www.rapidonline.com/thermo-technologies-3326107-tech-silicone-heating-foil-24v-100w-ipx7-07-6945) showed 31 in stock at £27.63 each excluding VAT. | One heater, one branch, gross 1.00 W/cm² nominal. Lowest heat flux of the options that fit. Existing timing and energy assumptions fail. |
| **Two 3326100** | [thermo item sheet, Conrad 1594209](https://asset.conrad.com/media10/add/160267/c1/-/gl/001594209DS01/datablad-1594209-thermo-tech-silikon-vaermefolie-sjaelvhaeftande-24-vdc-24-vac-75-w-skyddsklass-ip7x-l-x-b-100-mm-x-50-mm.pdf#page=1) gives 50 × 100 mm, 24 V AC or DC, 75 W ±10% each. [Rapid 07-6938](https://www.rapidonline.com/thermo-technologies-3326100-tech-silicone-heating-foil-24-v-75-w-ipx7-100x50-mm-07-6938) showed 23 in stock at £20.66 each excluding VAT, £41.32 per pair. | 150 W total, 1.50 W/cm² nominal across the two gross faces. Separate hot spots, sensors, cutoffs and one-side-only faults need assessment. |
| Larger 200 W formats | [3326101](https://asset.conrad.com/media10/add/160267/c1/-/gl/001594210DS01/datenblatt-1594210-thermo-tech-silikon-heizfolie-selbstklebend-24-vdc-24-vac-100-w-schutzart-ipx7-l-x-b-150-mm-x-50-mm.pdf#page=1) is 50 × 150 mm and 100 W. [3326105](https://asset.conrad.com/media10/add/160267/c1/-/gl/001594214DS01/datasheet-1594214-thermo-tech-3326105-3326105-tepelna-folia-200-c-200-w-ipx7-d-x-s-200-mm-x-75-mm.pdf#page=1) is 75 × 200 mm and 200 W. Both list 24 V AC/DC and ±10% power. | Two of the former or one of the latter require a larger flat footprint. No verified single 150–200 W, 24 V DC item fitting this base was found. A [custom silicone element](https://thermo.de/wp-content/uploads/2017/12/thermo_loesungen_silikon_spezifikation.pdf#page=1) requires a quotation and application-specific ratings. |

**US availability remains open.** The above quantities are supplier page snapshots. [Conrad International](https://help.conrad.com/hc/en-gb/articles/20532020801553-Delivery-Rates) excludes unlisted destinations and does not list the US. [Rapid's export policy](https://www.rapidonline.com/help/export) describes international sales and restrictions including some adhesives. US delivery of these self-adhesive parts was not confirmed. Ohio seller [KB-3D KEEN-100-24](https://kb-3d.com/store/heated-bed-electronics/269-keenovo-silicone-heater-100x100-100w-24v-1634503050201.html) displayed 14 units at $27.74 each. This different 100 mm square, 24 V, 100 W item uses a 100 kΩ NTC. [Keenovo's application](https://keenovo.store/collections/frontpage/products/keenovo-square-silicone-heater-3d-printer-build-plate-heatbed-heating-pad) is printer beds. Equivalent tolerances, DC operating range, wet-environment service and thermal limits remain unverified.

## Mounting and geometry review

The 3326107 and 3326100 sheets specify a self-adhesive silicone heater, fitted Pt100, approximately 250 mm leads, IPX7 and an **approximate 120–150 °C continuous range governed by adhesive**. The >200 °C free-air result is an overheating warning. Disregard the distributor's generic +200 °C operating figure. Both sheets' inch conversions conflict with the metric dimensions. The metric descriptions and distributor sizes agree. Rapid lists 1.6 mm material thickness. Obtain controlled drawings including sensor and termination thickness, tolerances, inactive zones and required clearances before relying on the envelope.

A 100 mm square centered on a 110 mm flat leaves 5 mm nominal per edge. Two 50 mm widths leave only 10 mm for the combined edge clearances and center gap. A formed base can lose that flat area to corner radii and outlet features. Require a supplier-qualified external dry interface, defined flatness, aging and delamination limits, lead strain allowance, local hot-spot maps and evidence for independent sensor and link response. No heater surface, adhesive or connection is qualified to contact water. Ingress protection for the foil says nothing about the completed assembly or repeated food use.

For a **hypothetical 110 × 110 mm internal wetted floor** with vertical sides and no slope, 1 g ≈ 1 mL gives depths of 6.61, 4.96 and 1.65 mm at 80, 60 and 20 g. The old 4 mm outlet sill would trap about 48.4 g, leaving only 31.6 g available from 80 g before other losses. A 1° tilt along one side changes depth across the floor by 1.92 mm. A wider base therefore requires a new drainage, level, liquid-sensing and thermal-coverage study. A smaller wetted area above a wide spreader changes these numbers and adds thermal resistance. Neither projected area nor gross watt density establishes conductance. Reweigh the whole vessel and repeat the [model comparison](../../tools/thermal/README.md).

## Electrical and time budgets

At 24 V take the specified power extremes of 90% and 110%. For a first resistive screen multiply those powers by (V/24)² using the [23.28–24.72 V supply envelope](../HARDWARE.md). High-side current is high-side watts divided by 24.72 V. The nominal-voltage label does **not** establish permission to operate at 24.72 V. Verify permissible voltage, minimum cold resistance, temperature coefficient, inrush, losses, duty and derating with the manufacturer.

| Load | Power range, W | Maximum calculated branch / total A | High input including 30 W controls | Ideal seconds at nominal / low power |
|---|---:|---:|---:|---:|
| 1 × 100 W | 84.68–116.70 | 4.72 / 4.72 | 146.70 W | 293 / 346 |
| 2 × 75 W | 127.02–175.05 | 3.54 / 7.08 | 205.05 W | 196 / 231 |
| 2 × 100 W, larger base | 169.36–233.40 | 4.72 / 9.44 | 263.40 W | 147 / 173 |
| 1 × 200 W, larger base | 169.36–233.40 | 9.44 / 9.44 | 263.40 W | 147 / 173 |

The [earlier comparison](heater-options.md) used 29,332.8 J for 80 g of water and 119 + 35 J/K of solids from 20 to 80 °C. This common basis ignores losses, gradients and taper. The new masses are unknown. With [the original controller](../RESULTS.md#heater-screen) the 40 kJ nominal command integral corresponds to only 200 equivalent full-power seconds. At the low corner a single 100 W foil could then supply only 16.94 kJ and two 75 W foils only 25.40 kJ. The former is below even the 20.09 kJ water-only requirement. At the high corner a nominal 200 W option could deliver 46.68 kJ within the same command integral. Any future model needs actual input-energy accounting, fresh limits and independent review.

**Reject the compact ceramic shortcut.** [Watlow CER-1-01-00540 drawing, notes 1–5](https://www.watlow.com/-/media/documents/cad-drawings/cer-1-01-00540-customer.ashx#page=1) gives 12 × 12 × 2.5 mm, a 3 mm hole, 24 V and nominal 100 W at 25 °C. [Big Chief](https://gobigchief.com/watlow/watlow-ultramic-24-volt-100-watt-ceramic-heater-cer-1-01-00540/cer-1-01-00540) offers it to order subject to review. The actual drawing gives 5.76 ±1.44 Ω. Two at the low resistance extreme could demand 282.91 W at 24.72 V even at 25 °C, exceeding the adapter rating before controls. Cold demand can rise further given the positive temperature coefficient. DC service and the highly concentrated heat path are also unresolved.

## Independent protection

**One-shot candidates.** [SCHOTT SEFUSE SM/A, pp. 12–13, ratings and note 3](https://media.schott.com/api/public/content/ff224fc379ec4eb09a770a547ac50b04#page=13) gives 7 A at 50 V DC for the three standard-lead parts below. Body dimensions are Ø2.5 ±0.3 × 9 ±0.3 mm. [ATC Semitec](https://atcsemitec.co.uk/product/sefuse-sm-a-thermal-fuse/) lists the variants. Stock, price and application authorization remain unconfirmed.

| Link | Rated functioning temperature | Operating range | Recommended maximum normal body temperature | Maximum temperature limit Tm |
|---|---:|---:|---:|---:|
| SM110A0 | 115 °C | 108–112 °C | 90 °C | 125 °C |
| SM125A0 | 131 °C | 124–129 °C | 96 °C | 200 °C |
| SM137A0 | 142 °C | 135–140 °C | 117 °C | 200 °C |

The [manufacturer's cautions, p. 21, Table 1](https://www.schott.com/-/media/project/onex/products/s/sefuse/product-variants-carousels/schott-thermal-links-brochure-english-01102018.pdf?rev=66eacde3203c4db6a546f08cac020afb#page=21) request consultation for SM series DC use, warn about self-heating and exclude high humidity and immersion. Require a qualified dry location with known thermal response. The nominal 7 A rating exceeds the calculated 4.72 A single-foil maximum and 3.54 A per 75 W branch. It is insufficient for either combined 150 W or 200 W at the high corner. A two-zone concept must detect asymmetry and independently stop both heat sources after one fails. Never add thermal-link ratings to claim a higher interruption capability.

Even the SM110A0 has only 8 °C between the top of its operating range and the low end of the adhesive's approximate continuous range, comparing temperatures at different physical points. This is **no demonstrated fault margin**. The higher-temperature links could act too late. Require actual normal link-body temperatures, installed interruption capability, lag, worst fault hot spots, post-trip peak and dielectric integrity. Tm is not a permitted continuous service temperature. No link is selected.

**Manual-reset supervision.** [JUMO 2026 US stock catalog, 00548737](https://www.jumo.net/attachments/JUMO/attachmentdownload?id=1333649#page=14) lists a safetyM STB 701150 for two 3-wire Pt100 inputs, 20–30 V AC/DC supply and $933.28. The [manual §§3.1, 6.3, 8.4, 8.6 and 8.11](https://www.jumo.net/attachments/JUMO/attachmentdownload?id=10701#page=37) gives a roughly 45 × 89.4 × 104.8 mm envelope, 12 W maximum consumption and a 30 V DC, 3 A maximum alarm relay rating. This is a candidate for independent supervision only. Even one 75 W branch exceeds that rating. Its minimum contact loading, compatible independently qualified sensors and monitored DC interruption remain unresolved. An unspecified embedded Pt100 does not establish compliance with §8.11. The device alone exceeds the [S3 placeholder](../bom.csv) by $873.28 before sensors or disconnects.

A smaller [Selco OM-212-QC](https://www.selcoproducts.com/product/12-disc-thermostat-manual-reset-om-212-qc) manual-reset surface disc opens at 212 ±5 °F (100 ±2.8 °C) and is offered by quotation. Its SKU page gives AC loads. The [OM family sheet](https://cdn.sanity.io/files/44jyxmio/production/ff942732b3dc07f9da156cbad36af36ed5654713.pdf) assigns 1 A at 30 V DC to the gold 603K type. That cannot be transferred to the listed silver 603U variant. Reject direct DC heater switching.

## Complete vessel alternative

[Thermowatt's beverage boiler](https://www.thermowatt.com/en/applications/coffee-and-beverage/beverage-complete-boiler.html) explicitly targets drinkable water and describes a custom stainless vessel, typically AISI 316, with brazed element and tailored connections. Its [separate beverage heater family](https://www.thermowatt.com/en/applications/coffee-and-beverage/beverage-heater.html) offers thermal-fuse options for phase-powered equipment. Neither page documents a protected 24 V DC assembly for this fill, dimensions or load. This is a manufacturer inquiry candidate only.

The [04C qualification request](../HEATER-RFQ.md) asks about the deeper custom pan, power tolerance, venting, complete drainage and repeated hot potable-water use. See the [food-contact review](food-review.md) and [bench gates](../BENCH.md). The request is unsent and all qualification gates remain open.

### Complete-appliance cross-check

Three near matches illustrate why the voltage and nominal capacity are insufficient.

- The [Handpresso Handcoffee Truck](https://www.handpresso.com/en/new-handcoffee-truck-24v-317.html) works at 24 V DC, 140 W and an 80 mL fill. Its [operating instructions](https://www.handpresso.com/en/index.php?controller=attachment&id_attachment=5#page=4) involve 2 bar and manual inversion. Reject it for an atmospheric gravity dispenser.
- The [DTS WH2480A1](https://dts-design.de/wp-content/uploads/2020/11/Boiler-Water-Heater-for-Cup-Filler-WH2480A1.pdf#page=1) is a 24 V **AC**, 80 W unit limited to 70 °C. Its model code cannot establish electrical or temperature compatibility.
- The [Whispaire WB25241](https://www.whispaire.co.uk/tea-mate-wb.html) has a low-water shutdown and thermal fuse, but the 24 V variant is 400 W and 2.5 L. Its power alone exceeds the earlier supply. An 80 g minimum batch is unverified.

No reviewed stock appliance is authorized for conversion. Use a separate, intact [manual kettle](../prototype/BENCH-KIT.md) for a reference. The integrated path requires written evidence for a complete vented module.
