# Heater decision after the narrow band failed in simulation

26 December 2026 · Supplier document review for H1 and S3 in the [hardware concept](../HARDWARE.md). No supplier has quoted, reviewed or tested this machine.

**Keep the integrated heater on hold.** Request a complete dry-side, broad-base heater and protected vessel assembly for evaluation on paper. The [controller study](../RESULTS.md#heater-screen) found no successful cases at 160 W and incomplete coverage at 200 W. Neither has a verified operating window. For recipe work, use an independently listed, intact temperature-controlled water appliance as a separate manual reference after verifying its exact model and permitted use. This gives up automatic water handling.

## Why reducing power alone fails

The 11 mm band on a 60 mm diameter shell has 20.73 cm² gross contact area. Scaling the model's assumed 3.4 W/K over 117 cm² by area gives 0.603 W/K. In the [recorded cases](../sensitivity.csv) both 200 and 140 W fault at 91.50 s into the cycle on inadequate indicated water rise. At 200 W the modeled element reaches 154.90 °C while the wall peaks at 25.59 °C by shutdown. This is a sensitivity case, not a measured bond or proof that every possible jacket fails. The shell case at 3.4 W/K succeeds but still reaches 132.30 °C at the element. A single wall reading cannot establish an element temperature limit.

For comparison retain the [simulator](../../sim/kettle.h) heater capacity of 35 J/K and the [CAD estimate](../RESULTS.md) of 119 J/K for the wall. Heating all three masses uniformly from 20 to 80 °C takes (80 × 4.186 + 119 + 35) × 60 = 29,332.8 J before losses. The times below assume constant input and ignore taper, gradients and losses. They screen this particular thermal mass only.

| Nominal power | Ideal time | Current at 24.72 V for fixed nominal resistance | Interpretation |
|---|---:|---:|---|
| 98 W | 299 s | — | Optimistic upper power for a variable-resistance PTC candidate |
| 100 W | 293 s | 4.29 A | Exceeds 225 s even with zero heater mass and this wall |
| 140 W | 210 s | 6.01 A | Insufficient energy at current software limit |
| 160 W | 183 s | 6.87 A | Little reserve for heat loss or electrical tolerances |
| 200 W | 147 s | 8.58 A | Higher heat flux and DC interruption burden |

The [controller](../../firmware/core/brew.cpp) counts duty at **200 W**. Its 40 kJ command limit corresponds to at most 200 equivalent full-power seconds, separately from the 225 s elapsed limit. At 140 W that supplies only 28 kJ. At 160 W it supplies 32 kJ, falling to 30.11 kJ at −3% voltage with fixed resistance. A 12 °C inlet with both solids initially at 20 °C already requires about 32.01 kJ by the same uniform-temperature calculation. Actual fill exchanges heat with the vessel. Refit the thermal model and energy accounting when the heater changes. Do not relax the shutdown limits to accommodate a part.

## What to request and what to reject

- **Request a custom assembly feasibility review.** [Watlow's thick-film conduction family, printed p. 490](https://www.watlow.com/-/media/documents/catalogs/strip-clamp-on.ashx#page=16) includes round 430 stainless units with a published family maximum of 11.6 W/cm². Component recognition is available on request. The [order table](https://www.watlow.com/-/media/documents/catalogs/specialty-heaters0220.ashx#page=14) lists TFA004JA03EL18B at 114 mm diameter, 120 V and 325 W. Even the 57 mm square TFA2E2EA010L18B is 120 V and its diagonal is 81 mm. Neither is a match. There is no confirmed 24 V, 50 mm product here.
- **Reject a concentrated stock element as a substitute.** [Watlow's ULTRAMIC order table](https://www.watlow.com/-/media/documents/catalogs/specialty.ashx#page=6) lists CER-1-01-00540 at 24 V and 100 W in a 12 × 12 × 2.5 mm body. That is 69.4 W/cm² over its gross face. This ceramic technology needs its own heat transfer assessment. It also misses the time budget. Current availability is unconfirmed.
- **Reject the low-voltage cartridge for this vessel.** [DBK ESH specifications](https://www.industrial-eu.dbk-group.com/all-products/ptc-cartridge-heater-esh) show a 12–24 V ESH-110-75 rated at most 98 W, with 220 °C maximum surface temperature, and ESH-100-55 at most 68 W. Neither maximum guarantees sustained heating. The supply envelope extends above 24 V. Liquid heating capability does not establish potable-water suitability, immersion depth, cleanability or safe dry operation.

For a proposed 50 mm circular face, gross area is 19.63 cm². At +3% voltage a nominal 200 W resistor draws 212.18 W, or 10.81 W/cm² gross. Reserving an illustrative 15% inactive area raises this to **12.71 W/cm²**, above the cited Watlow family maximum. A 160 W design gives 10.17 W/cm² under the same assumptions. Ask the supplier which area its limit uses, and for the actual active pattern, hot spots and tolerances. [Minco's heater FAQ](https://www.minco.com/resources/flex-heater-faq/) explains mounting, temperature and unheated lead regions for flexible heaters. Its ratings cannot be transferred to a thick-film assembly. A base change also affects the low outlet, shield, vessel tare, load cell temperature and wire forces. See the [unsent request](../HEATER-RFQ.md).

## Independent protection remains unresolved

| Supplier evidence | Decision |
|---|---|
| [SCHOTT SEFUSE SM series, ratings table and notes](https://media.schott.com/api/public/content/ff224fc379ec4eb09a770a547ac50b04?download=true&v=18465cc0#page=13) lists SM125A0 and SM137A0 with a 7 A, 50 V DC rating. Rated functioning temperatures are 131 and 142 °C respectively. | 200 W exceeds the current rating. Even 160 W reaches 7.23 A at +3% voltage and an assumed 5% low cold resistance. At 140 W the same check gives 6.32 A before installed derating. None qualifies. The simulated element peak cannot be mapped to link body temperature without measurements. |
| [JUMO safetyM 701150 ordering sheet](https://www.jumo.net/attachments/JUMO/attachmentdownload?id=1239216) lists 00548737 with two Pt100 inputs and a 20–30 V AC/DC supply. The [manual, §6.3](https://www.jumo.net/attachments/JUMO/attachmentdownload?id=10701#page=37) distinguishes manual-reset STB from automatic STW behavior. | Candidate independent supervision only. No demonstrated ability to interrupt this heater current directly at DC. Requires independent sensor coverage and a reviewed disconnection system, plus a separate final thermal link. |
| [Honest-Well KSD9700-LH](https://www.honest-well.com.tw/product/ksd9700-lh/) lists a 16 A, 24 V DC option and automatic reset. | Reclosure after cooling defeats the required latched shutdown. A current rating alone does not meet the function. |

Do not infer a trip setting from model limits, an AC contact rating, or a manufacturer's maximum part temperature. Require margins between worst normal conditions and earliest operation, and between latest fault operation including thermal lag and the first material or exposure limit. No pair has demonstrated both margins here.

## Independent water reference

| Exact supplier reference | Use and limitations |
|---|---|
| [Bonavita BV382510V manual, cover and preset selection](https://bonavita.co/s/files/1/0568/6132/7532/files/Bonavita_Electric_Gooseneck_Kettle_Manual_v-1662901522.pdf) | The 1 L, 1000 W manual identifies US commercial ETL coverage and an 80 °C preset. Prefer this scale for a manual comparator. The review did not establish minimum fill. Never infer that a single 60 g portion is an allowable kettle charge. |
| [BUNN H5E-DV PC 39100.0000](https://commercial.bunn.com/39100.0000) | Supplier displays UL and NSF marks, a 60–210 °F range and three programmable portions. 176 °F corresponds to 80 °C. A commercial 18.9 L dispenser is a lab comparator only. The minimum portion and its accuracy at 60 g are unverified. |

These are manufacturer statements. Check the current certification directory, nameplate revision, applicable jurisdiction and use category before relying on any mark. Neither listing covers this project. Leave the appliance separate and unmodified. Compare delivered mass and measured stream temperature independently of its setting. A manual result cannot validate the proposed automatic fill, gravity release or heater protection.
