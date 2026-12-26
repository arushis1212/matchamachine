# Simulation results

For the subsequent physical selection studies see [04B paired films](prototype/HEAT-TEST.md) and [04C custom vessel](prototype/VESSEL.md). The results below belong to the earlier geometry.

26 December 2026 UTC. Generated from the same C++ controller and plant in [host tests](../tests/brew/), [Pico diagnostics](../firmware/pico/) and the [standalone viewer](simulator.html). **No instrument readings or machine-made drinks were obtained.**

## Nominal reference run

| Event | Elapsed time | Observation |
|---|---:|---|
| Begin metering | 0.81 s | Cup has settled |
| Dose verified | 8.16 s | 1.9776 g actually lands in the virtual cup |
| Begin heat | 61.49 s | Cold pump has transferred 79.98 g |
| Cut heat | 222.65 s | Bulk 80.26 °C and probe ~79.69 °C |
| Start pour | 231.65 s | Bulk 80.96 °C |
| End pour | 241.65 s | 59.94 g delivered at 79.96–80.19 °C, mean 80.11 °C |
| Start wetting | 246.07 s | Lower switch active |
| End powered mixing | 261.07 s | Includes the low-speed finish |
| Parked | 265.68 s | Heater input 27.38 kJ (7.61 Wh), 20.04 g remaining in kettle |

The control cycle takes **4 min 25.68 s**. The operator's preparation, cleanup and time to safe access are extra. 27.38 kJ is simulated energy delivered by the heater, excluding supply losses, controls and motors. The water balance is 40.02 + 20.04 + 59.94 = 120.00 g. Do not infer cup temperature from the stream.

## Checks and counterexamples

- [64 variation cases](../tests/brew/cycle_test.cpp) passed. The bit mask combines six binary factors. Room 17/25 °C, inlet 12/25 °C, paired pump and valve rates 1.2/4.8 or 1.6/7.2 g/s, paired screw and motor gains 0.35/0.9 or 0.62/1.1 (screw in g/s), heater 188/212 W and paired probe bias and transfer loss −0.4/0.75 or +0.4/1.25 °C. Each case changes the noise seed. Factors within pairs are correlated. This is a deterministic regression grid, not a probability of success.
- [24 injected failures](../tests/faults/shutdown_test.cpp) latched a fault, withdrew every command and stayed latched. These include a post-pour spill with the cup still present, stop during rapid motion, and power-switch faults. A simulated open valve sent **79.98 g** to the cup despite a shutdown request. The secondary pan has geometric capacity only. The simulated contactor always opens when ordered. A processor that halts completely cannot run its own trip logic.
- [Scenario log](scenarios.csv) contains 32 runs. It adds [three faults](../tests/faults/metrology_test.cpp) for diverted tea, loss of cassette feedback and loss of outlet feedback, two temperature challenges, a correlated scale error and a chilled reference. Of these 32 runs, 29 faulted, two completed within targets and one completed outside them. terminal_ms records completion or fault. ms is five seconds later to include residual drainage and spin-down. water_C holds its last value when empty. Stream fields are blank before any delivery.
- With 6 °C line cooling or a +3 °C water-probe bias the delayed stream reading stopped delivery after **0.60 g** at about 74.96 or 77.01 °C respectively with ideal closure. A failed stream probe from the outset let 1.74 g through. The independent channel cannot undo early discharge. An additional +5 °C error on the outlet probe masks 6 °C cooling and allows an out-of-range drink. A separate lab reference is necessary.
- In the chilled case, 8 °C inlet water, 20 °C room, 119 J/K shell and 0.603 W/K coupling give 95.52 s, 1.978 g tea, 59.94 g water, 12.35–12.65 °C at the outlet and zero heater input. The model assumes a separate open heat circuit. No refrigeration or final drink temperature is predicted.
- Additional [regressions](../tests/faults/metrology_test.cpp) cover frozen time during heating, 0.15 g shed after dose verification, lost readings during closure, early or bouncing lift endpoints and an attempted heat short in chilled mode. Removing the cup with a 250 ms valve delay sends 1.50 g outside it. No containment is assumed.
- [CAD and sensor study](sensitivity.csv) records the terminal instant instead of running on. Fault IDs refer to [Fault](../firmware/core/brew.h). Times and temperatures are shown with calculation precision for reproduction. Physical uncertainty is much larger.

## Which geometry should be built?

**Do not release the heater drawing.** The original comparison uses a 45 J/K wall (90 g assumed steel). The unported [CAD shell](../cad/README.md) suggests 119 J/K (238 g) under the same 0.5 J/g/K assumption. Changing only wall capacity adds 27.88 s and about 4.83 kJ. At 150 J/K including a hypothetical allowance, the cycle takes 305.51 s. No actual vessel mass or effective heat capacity has been measured.

| Case at 200 W, 20 °C inlet | Heat link | Result | Peak heater / wall up to stop |
|---|---:|---|---|
| 90 g reference | 3.4 W/K | 265.68 s | 133.87 / 84.93 °C |
| 238 g shell | 3.4 W/K | 293.56 s | 132.30 / 84.10 °C |
| 238 g shell | 1.7 W/K | Heat-rise fault at 91.50 s | 115.09 / 31.29 °C |
| 238 g shell with area scaling | 0.603 W/K | Heat-rise fault at 91.50 s | 154.90 / 25.59 °C |

The last row scales the reference conductance by π × 60 × 11 / 11700, using nominal contact areas in mm². It assumes unchanged thickness and conductivity and ignores spreading, voids and local hot spots. A spreader could change the value substantially. A wall sensor alone can miss a hot element. At 140 W the area-scaled case also trips. **Do not lengthen the timeout to make the run pass.** Select a documented heater and spreader as a system with independent protection on the actual hot spot. If the supplier cannot support this application, use an independently qualified water module and rerun the tests.

## Fixture checks

[CAD volume estimates](../cad/loads.md) use stated density ranges and exclude unknown components. At 207.7–236.7 g the cup and grips alone cannot meet the 295–305 g start window. The separate carrier and fittings would need to account for 63.3–92.3 g to reach 300 g. The modeled dry assembly contributes 512.2–536.5 g before drives, already more than the original 450 g assumption. The 1 kg cell rating includes all supported loads even when tared.

[Tests](../tests/faults/metrology_test.cpp) reject three underweight cup cases and both 795 and 900 g empty cassettes with 6 g of powder. An illustrative 700 g cassette passes the start check and the delivery goals under the reference assumptions. In the [viewer](simulator.html), the corresponding 222 g cup, 900 g cassette and 700 g cassette setups also include the heavier CAD shell. Other CAD presets change thermal assumptions and retain the reference fixtures. No setup claims to reproduce an assembled machine.

The browser export adds recipe, scenario, setup, inlet, heater rating, feed rate, probe bias and line shift to every sample. The graph shows the element separately from the wall. Cup and cassette readings are filtered indications. They can be stale on sensor failure. The trace samples at most 250 ms apart and at stage changes. Peaks between samples can be higher. The study runners instead examine each 10 ms model tick.

## Metering limits

An individual +0.15 g cup shift gives 1.826 g tea and a −0.15 g shift gives 2.140 g. The cassette comparison rejects both before adding water. **Coordinated errors remain undetected.** A cup shift of +0.15 g and cassette shift of −0.15 g give 1.979 g indicated cup gain and 1.974 g indicated cassette loss while only 1.826 g lands. Select the weighing assembly by independent calibration on a loaded warm fixture. A lower-drift sensor or a separate small weigh cup may be necessary.

At 8 g/s and 250 ms valve delay the model delivers 62.00 g, already on the upper boundary. At 260 ms it trips on closure time in the default-flow test. At 3.5 g/s steady flow the simulation succeeds, but declining gravity head and wetting lag remain to be measured. Treat the flow margin as unproven.

## Heater screen

[336 runs](heater-screen.csv) from [this runner](../tools/study/heater_screen.cpp) use the same controller without retuning. Across each row and column below, the count is successful deliveries out of 12 combinations of wall capacity (119 or 150 J/K), inlet (12 or 20 °C) and supply (23.28, 24 or 24.72 V). Room and initial solids are at 20 °C. The model assumes fixed resistance, so input power at full duty is nominal watts × (supply / 24)². The command budget still assumes 200 W. Peaks include 30 seconds of passive cooling after the terminal event.

| Nominal | 0.603 W/K | 1.7 | 2.6 | 3.4 | 4.5 | 6 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 140 W | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 160 W | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 180 W | 0 | 1 | 5 | 4 | 4 | 4 | 3 |
| 200 W | 0 | 0 | 11 | 11 | 11 | 11 | 9 |

74 cases met the delivery goals. 258 tripped the heater checks and four tripped stream temperature. At 200 W and 2.6–6 W/K the failing corner is the same in all four columns. The heavier 150 J/K wall, 12 °C inlet and low supply hit the 225 s heating deadline. At 1.7 W/K the highest simulated element temperature is **194.45 °C** despite a peak wall of only 87.26 °C. The controller has no direct measurement of that element. The table scores delivery alone and confers no thermal or electrical safety margin.

**Decision.** Reject the narrow area-scaled bond as a design basis. Keep the 200 W broad interface as a paper comparison only. A supplier would need to document effective mass, conductance, local flux, temperature and independent DC protective margins. The [heater review](research/heater-options.md) found no qualified combination. The [calibration tool](../tools/thermal/README.md) can evaluate independently recorded fixture data. The controller limits remain unchanged.
