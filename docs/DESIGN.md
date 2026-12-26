# One bowl from loose matcha

**Use [revision 04](prototype/README.md) for the physical design.** This document defines the revision 03 simulator. The new weighing modules, controls, guard and vessel require a different physical interface. No electronics drive this model.

Decision after the [seven evidence reviews](research/README.md), 26 December 2026. This is an engineering prototype in simulation. Select a **single-serving machine with a removable dry feeder, separate water heater and vertically retracting whisk**. Keep heat and motion off real hardware pending independent review. No person has tasted a drink from this design.

## What the operator does

Fit the clean, dry cup and whisk. Fit a dry dose cassette with enough siftable tea for one cycle, fill the cold tank, close the guard and request one bowl. Weigh dry tea, isolate it, heat a fresh batch, deliver by weight and whisk in the serving cup. The concept requires positive standstill, parked lift, stopped flow and a guarded hot compartment before cup access. Remove unused tea, let the isolated water compartment cool, drain residual water, then remove and wash the contact parts. No unattended repeat brew, milk path, self-clean claim or multi-day tea storage.

The controller models the automatic part of this sequence. Initial mass checks do not detect dirty utensils, a foreign object of matching weight or a wrongly fitted whisk. Guard unlocking, cleaning and permission to start another cycle require independent hardware and operator procedures.

## Decisions and alternatives

| Choice | Basis and tradeoff |
|---|---|
| Thin tea, hot | [Ippodo](https://global.ippodo-tea.co.jp/blogs/tea-recipe/basic-usucha-matcha) provides a repeatable hand reference. 2.00 g, **60 g** water as a convenient approximation of 60 mL, 80 °C at addition and 15 s powered mixing. Metering goals ±0.10 g, ±2 g and ±2 °C are experimental. Dose extremes give 3.06–3.62 g per 100 g water. Test the actual volumetric reference alongside. Defer thick tea and milk. |
| Thin tea, chilled | [Ippodo’s cold reference](https://global.ippodo-tea.co.jp/blogs/tea-recipe/cold-whisked-matcha) uses 2 g, 60 mL chilled water and 15 s whisking. Use a supplied cold batch, with heat independently disconnected. The proposed 5–18 °C stream band is an engineering test range. There is no chiller. |
| Removable ~40 mL stirred screw with separate 0.6 mm wiped screen and spring-closed shutter | [Packing and intermittent flow](research/powder-review.md) disfavor an open gravity chute and fixed pocket. At inferred 0.25 g/mL only 8 mL is needed per dose, plus screw hold-up and mixing room. Start with 0.3 mL theoretical displacement/rev. At 0.25–0.48 g/mL and perfect fill, 0.48 g/s requires 200–384 rpm. Measure actual fill and residue. The screen breaks lumps, the shutter isolates steam. If the cassette cannot deliver accurately after cleaning and reassembly, test a manually preweighed charge. |
| Three scales and a presence switch | Compare cup gain with loss from the whole cassette for tea and from the kettle for water. Tare a known clean platform, accept a 300 ±5 g **combined** fixture and cup reading in simulation. Actual mass must be calibrated. A 1 kg cell's data sheet allows 0.5 g repeatability error. A hotter cell can drift even more. Require independent balance trials or replace the metrology before use. |
| Cold pump, open-vented 150 mL kettle and gravity release | [Pump and thermal limits](research/thermal-review.md) rule out assuming a cold pump can meter hot water. An 80 g batch leaves about 20 g after pouring, keeping the outlet covered. The remainder must be drained after controlled cooling. Heat only after the shutter closes. Never rely on pump occlusion, the primary valve, a software fuse or a small drip tray alone. |
| 24 V, 200 W external jacket concept | At 80 g and 20 °C, water alone needs 20.09 kJ to reach 80 °C. The model predicts 145.63 s at full duty before coasting, then 85.20 °C peak even with an ideal bulk sensor. Taper the duty and observe a coast interval. An external adapter leaves mains outside, with hazardous DC power and stored heat still present. A separately qualified water module is the fallback if the protection chain cannot be qualified. |
| Single-direction 40 mm wire tool, 8 mm eccentricity, 70 mm lift | With 80 mm ID, nominal radial clearance is 40 − 8 − 20 = 12 mm. Flat-bottom static water depth at 60 mL is 11.94 mm. The head sits ~5 mm off the floor. Verify actual immersion and vortex depth. Lift clear for weighing to avoid buoyancy error. At 2,000 rpm tip speed is 4.19 m/s. [Whisk review](research/whisk-review.md) implies roughly 1.8–8.9 mN·m for an assumed power number 0.1–0.5. Measure torque and heat before choosing a winding. No reversal under load. |
| Detachable cup, shaft, screen, chute and wet circuit | [Cleaning evidence](research/food-review.md) supports removal and visual access. Printed parts stay outside food, splash, condensate and safety-critical load paths. No hot rinse when a bowl is removed. |
| Pico with separate interfaces | Avoid reliance on undocumented printer-board output ratings. The [firmware audit](research/firmware-review.md) separates model parameters from qualified hardware. The diagnostic binary exercises three scale interfaces and virtual loads. |

[Prior-art review](research/prior-review.md) flags UK adjustable gravimetric dispensing, Chinese weighed tea apparatus and other claims. The design has target feedback, no boiling/cooling recipe, no pipe flowmeter, a separate rear lift and no automatic rinse. These differences do not establish clearance. Resolve territory, families, current claims and appearance before commercialization.

## Control contract

A 10 ms model tick calls the same C++17 controller on host and Pico. The controller receives filtered scale outputs and lagged, digitized temperature observations. It cannot read the simulated true temperature. Stage times are model choices.

| Stage | Action and checks |
|---|---|
| Check | Require healthy chain, seated cup, raised head, closed outlets, plausible probes, empty kettle, settled cup and settled 50–800 g gross cassette. Lock the selected recipe. A separate safety system must already have locked the guard and verified the moving barrier and park pin clear. |
| Dose and verify | Full feed until 1.65 g then one fifth to 1.98 g. Close, wait ≥0.9 s, require cup gain and cassette loss each within 2.00 ±0.07 g and agreement within 0.06 g. This reserves 0.03 g per channel under the proposed error budget. Abort if stalled, outside band or not closed. |
| Fill | Pump to 79.9 g indicated. Check independent level, rise, time and no added powder. Recheck settled transfer through the first valve request. Chilled mode requires 5–17 °C indicated at fill completion and skips heat and coast. |
| Heat and coast | Clamp (82 − probe)/18 to 15–100% until 79.7 °C. Limit indicated water to 88 °C, wall to 105 °C, command integral to 40 kJ nominal and heating to 225 s. Require 9 s coast, probe 79–83 °C and wall below 88 °C. |
| Pour and verify | Heater off. Stop at 59.7 g indicated added mass. Check valve closure, destination mass and source decrease. Monitor independent outlet readings with a modeled 100 ms delay through closure. Require 78–82 °C hot or 5–18 °C chilled. Abort on loss after first detection or absent feedback after 300 ms with >0.5 g indicated. No mixing without a sample. |
| Lower, wet, whisk, finish | For both directions reject endpoints before 3 s, cut travel on first contact and require 100 ms stable by 5.5 s. Command 600/2,000/600 rpm for 2/11/2 s including transitions. Compare speed after settling. |
| Stop and park | Command zero, wait ≥1 s and ≤5 rpm indicated, then lift. Independent standstill confirmation still required. |
| Terminal | Reject repeated timestamps or active intervals over 50 ms. Requests expire on every step. Completion or any fault latches zero commands. A fresh state requires a deliberate external reset, physical inspection and new start. An independent watchdog must act if ticks cease altogether. |

## Limits of prediction

The simulator assumes calibrated zero and gain, bounded uniform noise, a first-order powder tail, an ideal valve with adjustable closing delay, constant nominal flows, lumped temperatures, a fixed temperature shift toward ambient, prescribed lift speed and a first-order speed response. No fluid dynamics, strength, electrode isolation, hot spot, contamination, screen fouling, foam, aroma or sensory performance is predicted. A good indicated dose can conceal drift. A correct bulk temperature can conceal excessive line cooling. The ideal disconnect is an assumption under fault injection. A mechanically jammed valve continues to discharge after power is cut.
