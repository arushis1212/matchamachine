# Two-film pan under the existing controller

**Reject the nominal 150 W pair as a drop-in change.** None of the 32 cases at 24 V and exactly 75 W per film completed delivery. Some combinations with higher power completed, including cases with severe modeled local overheating. A passing drink temperature cannot establish healthy film contact. This is a numerical study only. No power was applied to hardware, and the machine has no approved automatic heating path.

Run `make films` at the repository root to reproduce [2,016 rows](heater-runs.csv) with the [C++ study](../../tools/study/paired_heater.cpp). Every temperature, pressure implication and time below is calculated or modeled. Values beyond material limits are qualitative warnings only. The model contains no adhesive degradation, electrical breakdown, local vapor pockets or material failure.

## Physical assumptions

The [pan concept](../../cad/rev04/layout.py) has a 110 × 110 mm inside floor, 18 mm walls, 0.5 mm steel and a 3° uphill tilt toward +X. Two [Thermo TECH 3326100](../research/integrated-parts.md) foils are represented on the dry side. Their 100 mm axes follow X and 50 mm widths are centered at Y = ±26 mm. A denotes the +Y foil. This leaves 2 mm between them and nominal 4 mm lateral and 5 mm end margins. The proposed leads exit outward on the uphill short ends. These gross envelopes exclude lead transitions, bend radii, sensor bulges, corner radii, tolerances and actual trace patterns. No support or outlet can be assumed clear of those details.

- **Wall.** The ideal rectangular shell before ports has volume 111² × 18.5 − 110² × 18 = 10,138.5 mm³. At assumed 7.9 g/cm³ and 0.5 J/g/K this gives 80.09 g and 40.05 J/K. The 65 J/K alternative adds the equivalent of about 50 g of coupled steel. Neither includes a measured contribution from the scale, mounting or fittings.
- **Films.** Combined heat capacity is either 15 or 35 J/K, split equally even with one open circuit. At the distributor's nominal 1.6 mm thickness the two bodies occupy 16 cm³. The cases span roughly 0.94–2.19 J/cm³/K. The supplier has not validated either value. The combined intact conductance cases are 2.9, 4, 6 and 8 W/K. The first scales the original 3.4 W/K assumption by 100/117 from gross area. These values are sensitivity tests, not bounds.
- **Water coverage.** With 1 g ≈ 1 mL, a fully covered floor has depth normal to the bottom of approximately volume divided by area minus X × tan(3°), in consistent units. At the uphill heater edge X = 50 mm this gives 3.99 mm for 80 g and 3.16 mm for 70 g. The 1.6 mm pad thickness is below the steel. The footprint, including its uphill extent, determines nominal liquid coverage. Warping, tilt tolerance, trapped bubbles and a locally dry patch remain unmodeled. The originally modeled 6 mm sheathed water probe could be partly exposed. Depth, placement, stratification, bias and response need independent validation.
- **Outlet.** A separate 12 × 2 mm low-side opening near −X with a 0.5 mm sill avoids cutting the nominal film outlines. At 20 g the ideal water wedge spans only about 83 mm of floor and reaches about 4.37 mm at the low side. The [separate drainage screen](../../cad/rev04/drain.csv) estimates 12.08 s for 60 mL at 3° with an assumed discharge coefficient of 0.65 and no extra fall. The thermal study instead retains the simulator's 6 g/s constant flow, ideal closure and 1 °C stream loss. Delivery results are conditional on those assumptions. The [Müller valve and level review](../research/wet-parts.md) identifies additional uncertainties including retained drops, declining head, valve restriction and the ability to drain fully for cleaning.

## Closed-loop experiment

The [machine](../../sim/machine.cpp) runs its complete cycle on 10 ms ticks, including filling and controller feedback. Inlet temperature is 12 or 20 °C. Initial solids and room are at 20 °C. Actual simulated mass during heat is 79.980 g in all cases. The study rejects any powered tick below the proposed independent 70 g floor. No run reaches that floor while powered, so these runs do not exercise a physical level trip. The base simulator still models full thermal coverage above 50 g and a 60 g level indication. Those old assumptions are particularly weak during partial filling and after dispensing.

The [controller](../../firmware/core/brew.cpp) is unchanged. It checks a 3 °C indicated rise after 30 s, heat stage time ≤225 s and nominal command energy ≤40 kJ based on 200 W. Indicated water and wall limits remain 88 and 105 °C. The simulator's ideal wall disconnect remains at >110 °C. Its power feedback indicates only whether any commanded heating occurs. Film temperatures and individual branch currents do not influence the controller. Water and wall probes retain their 4 s and 6 s lags, with zero added calibration bias. The CSV's wall probe peak is the lagged model state before conversion to a digitized reading.

Each live film's full-power watts equal 75 × its output factor × (supply voltage / 24)². Factors are independently 0.9, 1.0 and 1.1 at 23.28, 24.00 and 24.72 V. These are fixed-resistance scenarios. Supplier DC operating range, temperature coefficient, actual electrical transients and deliverable power still require proof. The 32 combinations of wall, film capacity, coupling and inlet are repeated for each electrical case.

| Case | Simulation change |
|---|---|
| `paired` | 27 electrical cases per thermal combination. Each film receives half the nominal total conductance. |
| `open_b` | Nine electrical cases per thermal combination. Film B loses power, retains its mass and contact and can absorb heat from the wall. Its output factor is recorded as zero. |
| `weak_a` | 27 electrical cases per thermal combination. Film A retains full electrical demand while its conductance drops to 20% of its original share. This is a hypothetical loss of contact. |

For each film i, the model updates temperature by Δt × [duty × wattsᵢ − Gᵢ × (Tᵢ − T_wall)] / Cᵢ. Both transfers use the same wall state at the start of the tick. The shared kettle receives the conductance-weighted mean film temperature so its wall input is exactly the sum of those two transfers. Wall-to-water conductance remains 12 W/K. The model collapses the wall and bulk liquid into one state each, masking lateral gradients. Heat loss directly from the films to air is omitted, so predictions for poor contact can diverge sharply from a physical assembly.

The runner checks film energy consistency to 10⁻⁸ J per tick and rejects simulated steam. For all 288 equal-power intact cases it also compares both controller states and the heater, wall and water temperatures against the stock single-heater plant at every tick, with a 10⁻⁷ °C numerical tolerance. These checks establish computational consistency only.

## Results

`delivery_goals` requires Done, 2.00 ±0.10 g tea, 60 ±2 g water and the complete simulated stream between 78 and 82 °C. The counts are deterministic grid results, not probabilities. No temperature screen for the films is included in that delivery score.

| Case | Runs | Delivery goals | Rise stop | Command stop | Time stop | Stream stop | Any film >120 °C | Any film >150 °C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Paired | 864 | 102 | 0 | 165 | 597 | 0 | 192 | 0 |
| B open | 288 | 0 | 140 | 148 | 0 | 0 | 2 | 0 |
| A weak contact | 864 | 235 | 72 | 227 | 324 | 6 | 818 | 780 |

For the intact pair, the low corner of 127.02 W met delivery in **0/32**, the nominal 150 W in **0/32**, and the high corner of 175.05 W in **29/32**. The two outer corners combine the supply extreme with both output tolerances in the same direction. The middle case had 29 time stops and three command stops.

| Intact combined conductance | Delivery goals out of 216 | Of those, neither film above 120 °C |
|---|---:|---:|
| 2.9 W/K | 47 | 0 |
| 4 W/K | 28 | 26 |
| 6 W/K | 15 | 15 |
| 8 W/K | 12 | 12 |

Lower conductance stores more heat in the films and affects coasting and taper. The delivery counts give no reason to seek poorer contact. The 120 and 150 °C comparisons are the endpoints of an approximate adhesive-dependent continuous operating range in the [item sheets](../research/integrated-parts.md). Neither number is a permitted setting, a fault rating or a verified local bond temperature.

- **Nominal example.** With 40 J/K wall, 15 J/K films, 4 W/K coupling and 20 °C inlet, heat timed out at 225.01 s. The command integral reached 34.19 kJ while actual modeled input was 25.64 kJ. The maximum bulk temperature including coast was 79.32 °C. Taper and loss matter even though uniform heating of all three masses from 20 to 80 °C would take only 23.39 kJ.
- **Hidden open circuit.** A single active film still satisfies the model's binary current indication. Although all open cases eventually tripped, 148 stayed in heat for 199.97 s before the command check stopped them. One modeled active film reached 125.18 °C while the common wall in that run peaked at 65.87 °C. This is delayed rejection, with no per-branch diagnosis.
- **Hidden weak interface.** All 235 weak-contact deliveries had at least one modeled film above 150 °C, yet the lagged wall peak across all weak cases stayed below 90 °C. Excess heat stored in the modeled film can change the apparent delivery result. Once the material envelope is exceeded, the remainder of such a trajectory is a qualitative counterexample only. No predicted extreme should be interpreted as the temperature a real heater would survive or attain.

`heat_s` records elapsed heat stage time, including taper. `terminal_s` ends at the first Done or Fault from cycle start. Peak columns include an additional 30 s of passive evolution. Blank stream cells mean no water reached the receiver. Rise, command and timeout results subdivide heater fault 9. Stream is fault 16. The two timing checks use strict greater-than comparisons, so a 10 ms tick first observes the excess at 30.01 or 225.01 s.

**Disposition.** Retain only the unpowered fit study. Before reconsidering heat, require evidence of branch-specific interruption, independent element and level protection, verified local temperatures, film and vessel masses, a new thermal and drainage model and independent [bench qualification](../BENCH.md). The [offline calibration tool](../../tools/thermal/README.md) can screen a symmetric effective model on independent traces. It cannot identify both individual film interfaces from a single combined heater measurement.
