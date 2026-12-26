# What a complete heated vessel would have to deliver

**Request performance evidence for [04C](../../cad/rev04/CUSTOM.md). Keep heat disabled.** After the [two-film test](HEAT-TEST.md), we asked a different question. Would the existing controller work with a factory-integrated heater if its full-duty power, thermal contact and downstream losses were known?

[Simulation output](vessel.csv) · [C++ source](../../tools/study/vessel.cpp) · [Supplier findings](../research/integrated-parts.md) · [Unsent inquiry](../HEATER-RFQ.md)

Run `make vessel` at the repository root. The 1,008 runs use the original [controller](../../firmware/core/brew.cpp), bulk water model, 6 g/s constant discharge and ideal closure. No timeout, temperature or energy limit was changed. The study varies the commanded-on rate of thermal input at the element. This is neither power delivered to the water nor a nameplate rating. Compare the modeled actual energy with the controller's fixed 200 W command integral. The simulated 40 kJ check cannot be relied upon to measure input energy.

## Test conditions

Every combination of room 17/25 °C, inlet 12/20/25 °C, wall heat capacity 40/65 J/K, element capacity 15/35 J/K and element-to-wall conductance 4/6/8 W/K runs at both 1 and 2 °C stream loss. The effective wall assumptions at 0.5 J/g/K correspond to 80 and 130 g of steel, allowing about 18 or 68 g beyond the 62.15 g estimated shell. Coupled masses, mixing, loss to air, probe response and contact remain unmeasured. A single thermal state per component misses dry patches and local overheating.

The two outer power cases assume a hypothetical fixed resistance delivering 200 W ±10% at 24 V and voltage varying ±3%. The endpoints are 200 × 0.9 × 0.97² and 200 × 1.1 × 1.03². The five interior powers are sensitivity samples. No vendor has guaranteed those limits. All runs use the original nominal fill. The study aborts on any heating below 70 g or modeled steam. It does not exercise a real independent cutoff.

| Full-duty input, W | Delivery at 1 °C loss / 72 | Delivery at 2 °C loss / 72 | Highest modeled element, °C |
|---:|---:|---:|---:|
| 169.36 | 55 | 6 | 118.58 |
| 180 | 72 | 12 | 122.00 |
| 190 | 72 | 18 | 125.21 |
| 200 | 72 | 24 | 128.43 |
| 210 | 72 | 36 | 131.64 |
| 220 | 72 | 39 | 134.86 |
| 233.40 | 72 | 48 | 139.17 |

A delivery requires completion, 2.00 ±0.10 g dry dose, 60 ±2 g water and the entire simulated stream within 78–82 °C. Across both line-loss settings, 670 runs met these goals. These counts are grid results, not probabilities or thermal safety tests.

## Decision

- At 180 through 220 W, **360/360** met delivery with 1 °C loss and only **129/360** with 2 °C loss. At the first setting the coolest modeled drop was 78.201 °C and the slowest heat stage 223.41 s. The 0.201 °C and 1.59 s margins leave little room for missing effects. The proposed receiver thermometer alone cannot resolve that temperature margin.
- At 1 °C loss over those same five powers, raising conductance from 4 to 6 to 8 W/K lowered the worst predicted element temperature from 134.86 to 117.21 to 108.40 °C. The associated maximum heat times rose from 216.07 to 221.08 to 223.41 s. Ask for a supplier-measured equivalent near 8 W/K and local temperature data. The model cannot select a thermostat, fuse, adhesive or power switch.
- A 200 W ±10% nameplate leaves the weak electrical corner exposed. For the inquiry, ask whether a supplier can hold the on-state rate near 200 W across the actual voltage and temperature range. Even ±3% power spread at 24 V with ±3% line gives approximately 182.53–218.55 W in this simple model. This is an inquiry target only. It does not prove performance between the five sampled points.
- Prioritize a short, low-hold-up, thermally characterized path over higher power. Require measured source-to-stream histories through closure, independent branch interruption and low-water proof. A 1 °C constant deduction cannot stand in for an initially cold spout. Validate the [new drain geometry](../../cad/rev04/custom-drain.csv), the actual valve and fitted heat transfer on independent records before any decision to build a heated unit.
