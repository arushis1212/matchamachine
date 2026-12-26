# Independent control cabinet · placement study 04

![Proposed DIN rail placement and lengths of stock for the separate protective cabinet](cabinet.svg)

[Generator and geometric checks](cabinet.py) · [Component selection](../../docs/research/safety-parts.md) · [Limiter evidence](../../docs/research/integrated-parts.md)

**Scope.** This cabinet is separate from the tabletop fixture. It reserves space for protective supervision and a monitored stop test with a nonmoving, nonheating load. The protective controller, protective power supply and disconnects are candidates. The field guard, emergency stop and brake remain at the fixture. The Pico, machine power supply, motor drivers, heater power path and their protective hardware are outside this study. The graphic supplies no wiring, holes, release dimensions or approval for construction.

## Envelope and locations

The candidate [Rittal AX 1059.000](https://www.rittal.com/us-en_US/products/PG20231215SCH101/PG20231512SCH301/PRO70743?variantId=1059000) has a single door, nominal 800 H × 600 W × 400 D mm exterior and a supplied 545 W × 775 H mounting plate. Its published net mass is 35.5 kg before adding the equipment. Reserve an independent dry installation area with door swing, access and suitable structural support. The tabletop frame is excluded from that load path.

Coordinates below are in mm from the mounting plate's upper left, X right and Y down. Each row has two horizontal 35 × 7.5 rail segments at X70–225 and X285–475. The full-height centre duct separates them. The check keeps all layout envelopes at least 20 from plate edges and leaves at least 10 of rail beyond the outer equipment at each end. These allowances require verification against actual clips, clamps, fasteners and panel hardware.

| Rail centre Y | Left bay X ranges | Right bay X ranges |
|---:|---|---|
| 174 | 83–137 input protection allowance, 160–208 PULS supply | 297–333 branch protection allowance, 356–401 K1, 416–461 K2 |
| 400 | 82–127 Pilz base, 127–149.5 I/O, 149.5–172 motion monitor, 172–207 spare | 315–360 limiter LA, 380–425 limiter LB |
| 625 | 82–212 low-voltage terminals | 298–370 field terminals, 375–463 spare |

The paired top-row contactors are Siemens 3RT2015-1BB42. For each, the 58 H × 45 W × 73 D body has a further 20 depth allowance for a suppression accessory. Check the true installed profile. The middle-row logic group includes Pilz 772100, optional 772142 and 772170. Its maximum modeled depth is 120. Confirm extension compatibility, module order, end fittings and actual channel count. The input, branch protection and terminal blocks are blank spaces. The **35 and 88 spare lengths are separate**. They total 123 of 1,035 rail length, about 11.9%. The reserved gaps elsewhere are not counted as spare. Resize the cabinet or use an additional assembly if the selected protective and terminal hardware exceeds these allocations.

Both future [JUMO 00548737](https://www.jumo.net/attachments/JUMO/attachmentdownload?id=1239216) positions are on the internal backplate rail. The [701150 manual, §§3.1–3.3 and 8.6](https://www.jumo.net/attachments/JUMO/attachmentdownload?id=10701#page=20) shows 89.4 H × 45 W × 104.8 D and permits adjacent installation. This layout keeps 20 between cases. No door cutout or access to a live interior is assumed. Reserve 12 W maximum per limiter, 24 W total. These are future supervisory candidates only. Sensor independence, restricted reset access, load interruption and the final thermal protection remain unresolved.

## Spacing audit

The generator checks rectangles against the ducts, rail endpoints, divider allowance and each other. It conservatively extends each horizontal duct edge across both bays. For nominally centred device bodies it deducts 8 from **each** vertical gap to test sensitivity to a shifted rail clip. This is an assumed placement uncertainty. Obtain actual clip datums before any mechanical release.

| Envelope | Minimum above / below | Remaining above / below after shift | Source |
|---|---:|---:|---|
| Supply | 40 / 20 | 44 / 21 | [PULS §2](https://products.pulspower.com/us/mwdownloads/download/link/id/95/#page=4) |
| Logic group | 30 / 30 | 36.3 / 36.3 | [Pilz m B0 §5.1](https://www.pilz.com/download/open/OM_PNOZ_m_B0_1002660-EN-14.pdf#page=23), extended to the future group as a layout assumption |
| Contactors | 10 / 10 | 77 / 54 | [Siemens dimensions and required spacing](https://docs.rs-online.com/c824/0900766b814bb6fc.pdf#page=5) |
| Limiters | 20 / 20 | 42.3 / 42.3 | [JUMO §3.3](https://www.jumo.net/attachments/JUMO/attachmentdownload?id=10701#page=21) |

The PULS housing has 23 left to the input allowance and 27 right to the duct, both above its 15 requirement beside a heat source. The logic group is on a separate row from the supply and contactors, at least 108 laterally from the proposed limiters including the 35 spare slot. Pilz specifies 20 to adjacent heat sources. Preserve that distance if populating spare space. **Only 1 remains beyond the minimum under the supply in the shifted case.** Check actual ventilation paths, adjacent heat, lead bends, removable duct covers and access for release tools.

The depth calculation is 7.5 rail + 127 deepest body + 50 assumed service space = **184.5** from plate face. Require a measured 230 clear to the closest closed-door obstruction as a planning target, leaving 45.5 above the allocation. The nominal external 400 depth cannot establish that clearance. Internal door rails, cam locks, glands, shield hardware, harness loops, panel stand-off and component removal paths need a supplier drawing and physical check.

## Protective supply

[PULS CP20.241, DS-CP20.241-EN rev 2.4, §§2, 6, 10 and 23](https://products.pulspower.com/us/mwdownloads/download/link/id/95/) is a 48 W × 124 H × 127 D mm supply with a galvanically isolated SELV/PELV-rated output. Its nominal 24 V, 20 A rating is 480 W up to 60 °C under the manufacturer's stated conditions. The assumed orientation is vertical with the input side down. The unit is Class I and IP20, unsuitable for liquid exposure. The proposed supply belongs solely to a professionally engineered dry cabinet. Its component rating does not establish circuit separation or a safe fault current in the finished installation.

The [Pilz base manual, §§6 and 11](https://www.pilz.com/download/open/OM_PNOZ_m_B0_1002660-EN-14.pdf#page=45) requires one protected extra-low-voltage source for the safety system and input circuits. An initial provisioning check reserves 1.6 A for the base system, 8 A for the base's output supply and another 1 A for the two hypothetical limiters at 24 V. This gives **10.6 A** before separately supplied field loads, added module outputs and design margin. The figure is a capacity screen. It does not predict operating current. Do not count the contactor coils twice within that output reserve. Review the controller's 3 A inrush, the lock's 1.15 A solenoid peak and short input surge separately. A larger source increases the available fault energy. Validate protective separation, fault coordination, service isolation, grounding, loading, voltage tolerance, brownouts and restart behavior independently.

At 120 V AC input the supply's published typical losses are 15 W at 10 A and 29.6 W at 20 A output. A heat study must also include the installed logic, two 4 W contactor coils, protection hardware and the future limiters. Verify closed-door temperatures at each device under worst intended ambient and duty. The component spacing check supplies no thermal result. On 26 December 2026 the [seller listing](https://www.nexinstrument.com/cp20.241) showed USD 494 with conflicting availability messages. Obtain a quote before budgeting. No order was placed.

## Routing and stock study

The three 735 vertical runs reserve distinct corridors for incoming power, protective DC and field signals. The thin strip along the lower left reserves 4 × 440 of face area for a divider, with 95 depth allowed. This is a placeholder. The colours show intended routing zones only. Cable crossings, entries, shielding terminations, physical barriers and creepage distances require separate review. The two terminal areas reserve 130 and 72 of rail. Produce a cable schedule and verify the number, outer diameters, bending radii, segregation and service loops before accepting these sizes.

[Phoenix Contact 3240192](https://www.phoenixcontact.com/en-us/products/wiring-duct-cd-40x60-3240192) is the 40 wide × 60 deep minimum duct envelope in this study. Its published usable cross-section is 1,974 mm². An illustrative first-pass 30% fill allowance is 592 mm² of cable section per run. This is a planning assumption only. No actual harness fit, temperature or electrical spacing follows from the area calculation.

| Nominal stock | Proposed lengths in mm | Remaining after 3 mm per piece |
|---|---|---:|
| One [Phoenix Contact 0801733](https://www.phoenixcontact.com/en-us/products/din-rail-ns-35-75-perf-2000mm-0801733) 2 m perforated rail | 3 × 155 and 3 × 190 | 947 |
| One 2 m duct with lid | 735, 735, 200, 200, 80 | 35 |
| Second 2 m duct with lid | 735, 165, 160, 160, 200, 200 | 362 |

The nesting calculation assumes plain cut lengths with a nominal 3 mm loss per piece. Slot registration, end preparation, mounting holes, cover retention, minimum pack quantities and trim waste can change the stock demand. Do not cut from this diagram.

Run `python3 cabinet.py` to regenerate the SVG or `python3 cabinet.py --check` to recompute the dimensions, check the nesting and compare the sheet. Both use only the Python standard library.
