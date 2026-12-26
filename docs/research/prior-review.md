# Independent prior art review

26 December 2026 UTC. I reopened all ten patent pages and the public build sources linked from [patents and open builds](patents-and-open-builds.md). For GitHub I checked file contents directly, including the Olin repository through GitHub when raw URLs failed. Findings refer to these versions only. This is an engineering comparison. Official registers, prosecution, current legal status, enforceability and translated claim scope require separate professional review before commercial use.

## Mechanical and control comparisons

The nine rows' assignees, filing dates, status labels and displayed term endpoints agree with Google Patents when read as index entries. For each row I checked the claim section separately from the description.

| Record | Verdict and details to retain |
|---|---|
| [GB2631955A](https://patents.google.com/patent/GB2631955A/en) | **Confirmed.** Claims 1 and 10 involve a particular funnel. Claim 12 independently covers an adjustable powder flow arrangement with a load cell measuring dispensed mass and target-based feedback. Claim 13 adds slowing near target. Claims 24–25 describe the comparison and flow signal as a method and program. Changing only the actuator does not resolve this comparison. The priority table includes EP4747588A2 and WO2025017311A2 as stated. Also flag GB2645171A, JP2026527961A, CN121866449A and AU2024293041A1 for separate review. |
| [CN212346246U](https://patents.google.com/patent/CN212346246U/en) | **Confirmed.** Claim 1 has distinct cups, temperature sensing, weighing, pump and water quantity sensing on the guide pipe, cover-mounted brush drive and controller. Neither an automatic powder feed nor a powered vertical stroke is listed there. A translated brush name varies across passages. Do not infer wire material or a prescribed rotational speed. |
| [CN111789489B](https://patents.google.com/patent/CN111789489B/en) | **Confirmed with additions.** Claim 1 adds insulation, pipe endpoints, boiling and cooling, proportioning, and foam formation. It also describes automatic hot-water cleaning after removal of the beverage. Include that last sequence in any later comparison. Use the grant when comparing the [earlier application](https://patents.google.com/patent/CN111789489A/en). |
| [US9955816B2](https://patents.google.com/patent/US9955816B2/en) | **Confirmed.** Claim 1 specifies a removable receiver and relative outlet height in a milling arrangement. These elements distinguish it from the general idea of dropping tea into a bowl. |
| [US10029221B2](https://patents.google.com/patent/US10029221B2/en) | **Confirmed.** Claim 1 specifies different blade and paddle shapes on opposite faces, fewer paddles and no vertical superposition. Claims 3–6 add distinct equipment combinations. Claim 6 heats liquid in the tank, not the mill itself. |
| [US10524612B2](https://patents.google.com/patent/US10524612B2/en) | **Confirmed.** Claim 1 uses a removable sieve in the first boiler and a removable second boiler with milk heating, mixing and planar magnetic drive. |
| [USD1027553S1](https://patents.google.com/patent/USD1027553S1/en) | **Confirmed.** The sole claim addresses appearance. Both related design identifiers appear. This is not a review of visual similarity to proposed CAD. |
| [US6783089B2](https://patents.google.com/patent/US6783089B2/en) | **Confirmed.** Claim 1 links direct quantity sensing in a grinder basket with delayed shutdown. Do not assume it requires a particular load cell. |
| [KR200209716Y1](https://patents.google.com/patent/KR200209716Y1/en) | **Confirmed.** Single bowl geometry claim. No automatic control basis. |
| [LouJi product page](https://lou-ji.com/matcha-machine) | **Partial.** The page advertises pending IP. Its footer lists US application 19/871,779 and PCT/IB2026/062465. These are application identifiers. No claims or published patent numbers were verified for either. |

## Build and software evidence

| Source linked from the report | Verdict |
|---|---|
| Olin project, final report and sketch | **Confirmed.** Final report blob `eed3952154c3` documents screw sway, tilt risk, a second controller and 300/700/800 rpm requests. Sketch blob `53dbcd9b813f` requests 250/300 and 2,900/3,000. No calibrated shaft speed or foam result follows. |
| UT Austin, NC State and hand-driven print | **Confirmed.** The UT text identifies 11 driving and 32 driven teeth, slipping joints and a revised crank. The ratio is 2.91 to one, so the driven gear turns at 11/32 of input speed. NC State lists four subsystems and a 175 °F target, equivalent to 79.44 °C. The print listing describes eight starts and about 45 mm travel. These are design statements. |
| GaggiMate master | **Confirmed.** Heater implements PID, feedforward and an autotune failure path. Controller handles missing pings and thermal shutdown. HardwareScale separates read failures, stability, bounded zero tracking and an initial tare fallback. Do not import a fallback into a safety interlock. Desktop mock controller described in sim/README. Project README states CC BY-NC-SA 4.0. |
| Gaggiuino release/stm32-blackpill | **Confirmed.** Scale, predictive estimate and watchdog code are present. Main sketch blob `cdfb2ecda5df` requests pump and boiler shutdown inside a retry loop, but NaN equality cannot reliably enter it. Test invalid input in the actual build configuration. Branch licence states CC BY-NC 4.0. |

No demonstration above validates this project's thresholds, automatic cleaning, safe heater operation or component ratings. No commercial reuse rights or absence of other relevant prior art were established.
