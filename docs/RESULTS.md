# Simulation results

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
| Start wetting | 245.97 s | Lower switch active |
| End powered mixing | 260.97 s | Includes the low-speed finish |
| Parked | 265.48 s | Heater input 27.38 kJ (7.61 Wh), 20.04 g remaining in kettle |

The control cycle takes **4 min 25.48 s**. The operator's preparation, cleanup and time to safe access are extra. 27.38 kJ is simulated energy delivered by the heater, excluding supply losses, controls and motors. The water balance is 40.02 + 20.04 + 59.94 = 120.00 g. Do not infer cup temperature from the stream.

## Checks and counterexamples

- [64 variation cases](../tests/brew/cycle_test.cpp) passed. The bit mask combines six binary factors. Room 17/25 °C, inlet 12/25 °C, paired pump and valve rates 1.2/4.8 or 1.6/7.2 g/s, paired screw and motor gains 0.35/0.9 or 0.62/1.1 (screw in g/s), heater 188/212 W and paired probe bias and transfer loss −0.4/0.75 or +0.4/1.25 °C. Each case changes the noise seed. Factors within pairs are correlated. This is a deterministic regression grid, not a probability of success.
- [24 injected failures](../tests/faults/shutdown_test.cpp) latched a fault, withdrew every command and stayed latched. These include a post-pour spill with the cup still present, stop during rapid motion, and power-switch faults. A simulated open valve sent **79.98 g** to the cup despite a shutdown request. The secondary pan has geometric capacity only. The simulated contactor always opens when ordered. A processor that halts completely cannot run its own trip logic.
- [Scenario log](scenarios.csv) captures nominal, 24 faults and two hidden temperature errors. terminal_ms is time of completion or fault. ms is five seconds later, to include ongoing drainage and spin-down. Water_C is stale in an empty vessel. Stream fields are blank if no water came through. Controller completion and delivery acceptance are separate. With 6 °C of line loss the mean stream was 75.11 °C. With +3 °C probe bias it was 77.17 °C. **Both cycles completed.**
- [CAD and sensor study](sensitivity.csv) records the terminal instant instead of running on. Fault IDs refer to [Fault](../firmware/core/brew.h). Times and temperatures are shown with calculation precision for reproduction. Physical uncertainty is much larger.

## Which geometry should be built?

**Do not release the heater drawing.** The original comparison uses a 45 J/K wall (90 g assumed steel). The unported [CAD shell](../cad/README.md) suggests 119 J/K (238 g) under the same 0.5 J/g/K assumption. Changing only wall capacity adds 27.88 s and about 4.83 kJ. At 150 J/K including a hypothetical allowance, the cycle takes 305.31 s. No actual vessel mass or effective heat capacity has been measured.

| Case at 200 W, 20 °C inlet | Heat link | Result | Peak heater / wall up to stop |
|---|---:|---|---|
| 90 g reference | 3.4 W/K | 265.48 s | 133.87 / 84.93 °C |
| 238 g shell | 3.4 W/K | 293.36 s | 132.30 / 84.10 °C |
| 238 g shell | 1.7 W/K | Heat-rise fault at 91.50 s | 115.09 / 31.29 °C |
| 238 g shell with area scaling | 0.603 W/K | Heat-rise fault at 91.50 s | 154.90 / 25.59 °C |

The last row scales the reference conductance by π × 60 × 11 / 11700, using nominal contact areas in mm². It assumes unchanged thickness and conductivity and ignores spreading, voids and local hot spots. A spreader could change the value substantially. A wall sensor alone can miss a hot element. At 140 W the area-scaled case also trips. **Do not lengthen the timeout to make the run pass.** Select a documented heater and spreader as a system with independent protection on the actual hot spot. If the supplier cannot support this application, use an independently qualified water module and rerun the tests.

## Metering limits

A +0.15 g simulated reading shift accumulated over four seconds allows **1.826 g** to be accepted. The opposite shift allows **2.140 g**. Both are outside 1.90–2.10 g. Select the weighing assembly by independent calibration on a loaded warm fixture. A sensor with lower drift or a separate low-capacity intermediate weigh cup may be necessary. Reading resolution cannot settle that choice.

At 8 g/s and 250 ms valve delay the model delivers 62.00 g, already on the upper boundary. At 260 ms it trips on closure time in the default-flow test. At 3.5 g/s steady flow the simulation succeeds, but declining gravity head and wetting lag remain to be measured. Treat the flow margin as unproven.
