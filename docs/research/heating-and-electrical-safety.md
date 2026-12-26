# Heating, pumping and protecting a single serving

Desk review, 26 December 2026. Links below were opened. Component specifications apply to the named variants only. Calculations and proposed controls are marked separately. No prototype was powered. These are engineering requirements for review, not permission to wire a heater or serve drinks.

## What the power budget buys

| Evidence and locator | Finding | Decision consequence |
|---|---|---|
| Mean Well [GST280A](https://www.meanwell.com/Upload/PDF/GST280A/GST280A-SPEC.PDF), pp. 1–2 | Class I external supply, C14 inlet, 24 V model rated at 11.67 A. Lists UL 62368-1. | Nominal 280 W output. Retain the protective earth connection. Equipment certification is separate. Check the actual connector, cable, input voltage and ambient derating. |
| Mean Well [GST220A](https://www.meanwell.com/Upload/PDF/GST220A/GST220A-SPEC.PDF), p. 2 | 24 V at 9.2 A, 221 W rated. | Only about 21 W beyond 200 W. Reject for concurrent loads without a worst-case budget. |
| [Missouri Wind and Solar](https://windandsolar.com/products/24-volt-300-watt-folded-dc-submersible-water-heating-element), specifications | 24 V, 300 W, stainless tube 8 mm diameter, 177.8 mm long, 100 mm foldback, 1-inch NPT. Listed at $37.99 on review. | 12.5 A exceeds both supplies. The listing gives neither an approved food path nor a safe immersion depth for this volume. Reject. |
| [Vishay NTCAIMME3](https://www.vishay.com/docs/29131/ntcaimme3.pdf), pp. 1, 3 | 10 kΩ ±3% at 25 °C, B25/85 = 3984 K ±0.5%. Reaches 63.2% of the change in 1.5 s from 25 °C air to 85 °C water. Prefers at least 10 mm liquid contact. | This time applies to this probe and test. Use the actual curve, immersion and divider. A 100 kΩ part needs its own calibration and fault thresholds. |
| [Analog Devices DS18B20](https://www.analog.com/media/en/technical-documentation/data-sheets/ds18b20.pdf), pp. 1–3 | ±0.5 °C from −10 to +85 °C, 750 ms maximum conversion at 12 bits. | Conversion delay adds to the unverified time constant of any sheath. Check CRC, sample age and completion. |
| [Omega RTD tolerance guide](https://dk.omega.com/temperature/pdf/pt100_tolerance.pdf), class A equation | ±(0.15 + 0.002 × magnitude of the Celsius reading), or ±0.31 °C at 80 °C for a conforming element. | The guide covers Pt100. Confirm a specific Pt1000 probe's class, response and readout error before choosing it as the reference. |

**Calculation.** A nominal 24 V, 200 W resistive load draws 8.33 A and has 2.88 Ω resistance. At 5% higher voltage and unchanged resistance it takes 220.5 W. Use actual voltage tolerance and minimum cold resistance for qualification. Duty control reduces average demand but does not eliminate peak current. The nominal 80 W left on the larger supply must cover auxiliaries, converter loss and transients. No specific 150–200 W heater, bonded interface, connector, power stage or thermal cut-out assembly has been qualified.

**Independent check of the repository model.** Start the heater, wall, water and ambient at 20 °C. Apply 200 W until bulk water first reaches 80 °C. Turn off and record the peak during the following minute. I repeated the three energy balances from [the kettle](../../sim/kettle.cpp) with 10 ms Euler steps, no flow, nominal parameters. Ideal time is mass × 4.186 × 60 / 200. All values below are calculations.

| Water, g | Water only, s | Model, s | Heater / wall at switch-off, °C | Peak water, °C |
|---:|---:|---:|---:|---:|
| 60 | 75.3 | 118.68 | 145.4 / 92.3 | 86.26 |
| 70 | 87.9 | 132.19 | 146.5 / 92.7 | 85.69 |
| 80 | 100.5 | 145.63 | 147.3 / 93.0 | 85.20 |
| 120 | 150.7 | 199.11 | 149.5 / 93.9 | 83.87 |

The 80 g ideal lower bound becomes 124.5 s if the heater and vessel heat capacity of 80 J/K is included with perfect coupling. Heat stored in the hotter metal continues into the water. Even perfect bulk sensing gives overshoot. An ordinary lagging probe can make this worse. Treat these metal temperatures as a warning about the assumed coupling. They do not establish acceptable surface temperatures.

For an integrated heater, taper before the target, predict coasting from the two temperatures, and require a settled delivery reading. Bound time and energy independently of control error. Compare this with tuned PI with integral clamping on the same variation tests. Measure the top, bottom and delivered stream. A single well-mixed state cannot bound stratification or outlet cooling. Verify low fill, hot restart, scale and sensor separation before tuning. An unmodified external temperature-controlled appliance avoids making this prototype responsible for heating. It leaves the risk of handling hot water.

## Which water path can actually deliver the dose?

[Adafruit 1150](https://www.adafruit.com/product/1150), description and technical details, specifies a 12 V peristaltic pump, 200–300 mA, 0–40 °C working temperature, up to 100 mL/min and a reported half-metre water self-prime. The vendor warns the nominal 2 mm ID × 4 mm OD silicone tubing varies. It directs food applications to separate tubing. Allow **at least 48 seconds** for 80 mL at the published maximum. A 300 mm run of 2 mm ID holds about 0.94 mL before fittings, calculated as π × radius² × length.

Use only as a cold-side comparison. No support here for hot pumping, a fixed pulse-to-mass constant, an anti-siphon seal or a rated wear life. Diaphragm pumps would add wetted valves to inspect. A gravity outlet needs a normally closed, hot-rated device and a physical limit on stored volume. Weigh delivered water after settling, include flight and drips, and compare full and nearly empty head, dry and primed tubing, and new and aged tubing. Measure retained mass and leakage with power off. Qualify the exact wetted tubing, connectors and cleaning cycle for temperature, flex life and food contact. Silicone, Tygon and PharMed names alone cannot demonstrate that.

## Hazards and independent barriers

* [IEC 60335-1:2020](https://webstore.iec.ch/en/publication/61880) covers household appliances including DC units. [IEC 60335-2-15:2024](https://webstore.iec.ch/en/publication/70372), scope and revision notes, includes liquid heaters up to 250 V including DC. Examples include coffee makers and kettles. Revisions address spills around removable vessels, glass impact and handles. [Intertek's UL 1082 update](https://cdn.intertek.com/www-intertek-com/dms-legacy/UL-1082-Rev-9-28-2017-ED-1-15-2020.pdf), pp. 1–5, discusses household brewers, thermostats and operating cycles. Ask the test laboratory to determine applicable editions, national adoption including UL 60335, mixer requirements and abnormal-operation tests. The full current standards were not audited.
* The [IEC TC61 explanation](https://assets.iec.ch/public/tc61/61-6831A-INF.pdf?2026082220=#page=7), Figure 5b discussion, illustrates isolation and less than 42.4 V for dry-skin shock considerations. A voltage label alone cannot establish SELV or wet-use suitability. [GlobTek's comparison](https://www.globtek.com/en/technical-articles/limited-power-sources-lps-iec62368-1-vs-ul1310-for-ac-dc-power-supplies-and-adapters) gives 100 VA continuous ceilings for LPS and UL 1310 Class 2. At 24 V this corresponds to 4.17 A. A 200 W rail exceeds both. Class I earthing, Class II insulation and Class 2 power limitation are distinct.
* Keep line power and the adapter dry, external and away from overflow. Have a qualified person verify protective earthing, insulation, local ground-fault protection and the spill path. [CPSC GFCI guidance](https://www.cpsc.gov/s3fs-public/099_0.pdf), p. 1, covers shock protection. It cannot detect a normally conducting runaway heater.
* [Sensata 3NT](https://www.sensata.com/sites/default/files/a/sensata-3nt-thermostat-datasheet.pdf), electrical ratings, lists 10 A at 240 VAC and only 1 A at 30 VDC. The AC figure cannot justify 10 A DC. [Omron G9EA-1](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g9ea.pdf), contact ratings, illustrates a real DC breaking specification including 60 A at 400 VDC on one variant. This is an example, not a selected relay. Verify exact load, polarity, life, ambient, coil interruption and fault-current coordination. A 24 V coil marking says nothing about the contacts' DC breaking ability.
* [South Australia hot water guidance](https://www.sa.gov.au/topics/energy-and-environment/safe-energy-use/hot-water-safety) reports third-degree burns possible at 60 °C in five seconds for adults or one second for children. No comparable verified human thresholds at 65, 70, 75 or 80 °C were used. Never design around a reaction time. [CPSC Keurig recall](https://www.cpsc.gov/Recalls/2014/keurig-recalls-mini-plus-brewing-systems), hazard and incidents, records roughly 200 escape reports and 90 burn injuries. Guard the stream and whisk, retain the bowl, vent away from hands and contain a full release even without a bowl.

**Proposed fault requirements for design review.** No numerical trip setting can be chosen from these papers alone.

| Fault | Independent response to demonstrate before hot trials |
|---|---|
| Broken or shorted probe, stale conversion, plausible detached reading | Reject bad readings, compare independent wall and liquid readings and rate of rise. Require independent physical temperature limitation even if both readings look valid. |
| Empty, partially filled, blocked outlet, blocked vent | Prove minimum fill separately. Prevent pressurisation by geometry. Test independent, non-self-resetting overtemperature protection at the actual hot spot. |
| MOSFET shorted, controller stalled or reset | Default off. Independent de-energise-to-open disconnect with manual reset and proof of interruption. An ordinary current fuse cannot detect a normal-current stuck-on heater. |
| Disconnect welded | Separately mounted one-shot thermal link capable of interrupting the actual DC heater circuit, independent of the welded path. Confirm tolerance, aging, thermal lag and installation with supplier and lab. |
| Leak, missing bowl, guard open or loss of power | Remove heat, drive and release permissions independently of software. Contain residual flow and stored heat. Prevent automatic restart. |

**Stop condition.** No matching high-current DC thermostat and thermal link pair has been verified here. Keep the integrated heater schematic conceptual, with outputs disabled, until electrical, thermal, mechanical, food-contact and single-fault review are complete. Run destructive faults in simulation. Hardware fault qualification belongs in a suitably equipped laboratory.
