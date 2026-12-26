# Mechanical layout · concept 01

![Dimensioned front and raised-head views of the proposed matcha brewer](overview.png)

[STEP assembly](machine.step) · [Geometric test results](clearance.txt) · [Parametric source](machine.py) · [Design rationale](../docs/DESIGN.md)

This is a packaging model for mechanical review. The STEP opens with the whisk down and the powder shutter closed. The large view shows the fill position. The cup section illustrates a nominal 60 mL water level. Dimensions are in millimetres. **Do not fabricate a heated or powered machine from these files.**

## Layout and load paths

The origin is directly below the cup centre on the bottom of the chassis. +X is right, +Y is rearward and +Z is up. The work surface under the secondary pan is Z = −23. The main base including controls spans 296 × 218 and the top of the mast is Z = 315. Allow 330 × 252 × 338 including the pan, plus access space at the front, rear and top.

| Element | Nominal geometry | Reason to check |
|---|---|---|
| Cup | 80 ID, 82 OD, 60 deep, interior floor Z53, lip Z113 | Removable formed stainless vessel. No handle or final docking feature has been chosen. Verify the cold and hot installed heights. |
| Weigh bridge | Two rails support a 3 thick bridge. The central drip drawer runs underneath. | The cup stands on a 90 diameter platform. Only its pad loads the free end of the beam. Keep drawer, walls, wiring and lift mechanically separate from the weighed assembly. |
| Lift | Single rear screw with paired guides. Axis X0 Y8. Stroke 70. | A single carriage avoids synchronizing two screw motors. The 40 diameter spring head has 5 floor clearance down, 15 above the rim up and 12 to the nearest inner wall. Verify flex, runout and stop tolerances. |
| Powder path | X−26 Y−16, nominal 12 bore. Upright 36 ID hopper with 41 depth before throat and stirrer clearance, about 42 mL gross. | One dry, removable charge cassette. Keep all contact surfaces accessible. The flat transition and central throat are candidates for bridge tests. |
| Water path | X26 Y−16, nozzle end Z133. Side take-off centre Z175, 4 above kettle floor. | The kettle, gravity tube and normally closed valve travel together on the second scale. Route supply and signal leads with compliant loops. Measure retained water and valve tail independently. |
| Tanks | Kettle X86 Y−16, reservoir X98 Y53. Both 56 ID, design fill limits 150 mL each. | The kettle has 67 internal depth and the reservoir 69. This allows modest space above the nominal fill, subject to displacement by fittings. Cold pump space Ø36 × 80. Open discharge above a lid inlet and separate vent prevent a rigid feed connection to the scale. |
| Catchment | Separate 330 × 252 stainless pan, 18 internal depth. | At 10 depth the static volume exceeds 790 mL after subtracting feet. This reserves 8 of freeboard. Full nominal stores plus the 60 mL serving total 360 mL. Test actual leak trajectories, slopes, splashes, obstruction and slosh. There is no claim that liquid will reach the pan or remain contained. |

Both cells use the 47 × 12 × 6 envelope from [TAL221, dimensions drawing](https://cdn.sparkfun.com/assets/9/9/a/f/3/TAL221.pdf). The 1 kg rating includes all attached hardware, tubing loads and dynamic reactions. The model omits the holes, overload stops, thermal breaks and wiring. Match pads and fasteners to the purchased part. Weigh the complete fixture before setting firmware thresholds. Validate off-axis moment, temperature at each cell and drift. See [powder review](../docs/research/powder-review.md).

## What the solids represent

- **Dry cassette.** The screw has an 8 pitch, 10 core diameter, 12.4 flight diameter and nominal 0.9 flight thickness in a 13 bore. The annular swept volume between turns is approximately π × (6.2² − 5²) × (8 − 0.9) = 300 mm³. This is a displacement estimate. Leakage, packing and incomplete filling govern the dose. The sieve disc stands for a purchased 0.6 mm opening screen. Shutter, wiper and stirrer are closed-state placeholders. Couplings, bearings, return spring, actuator travel, the seal and removal paths need detailed design.
- **Heat and water.** The model reserves an 11 high bond area 11–22 above the kettle floor. The adjacent 50 high assembly represents spreading and insulation. At 200 W, concentrating heat into that bond alone gives roughly 9.65 W/cm². The Ø60 × 69 outer kettle around a Ø56 × 67 cavity is a packaging envelope. If made entirely from stainless steel at an assumed 7.9 g/cm³, that shell would weigh about 238 g versus the simulator’s 90 g wall. Refit the model to measured mass, heat capacity, coupling and losses before using time predictions. No suitability, heat transfer or insulation rating has been established. An 80 mL static charge is about 32.5 deep. During discharge the heater must remain de-energized. Account for residual heat, probe immersion, scale drift and complete controlled drainage. Pipe solids mark outside routing. They have no fluid bores, bend qualification or valve internals. See [thermal review](../docs/research/thermal-review.md).
- **Whisk.** The thin loops illustrate sections around a spring core. They do not describe how to wind, join, retain or balance a real food-contact whisk. Use a purchased assembly and obtain rated speed, load and retention data. Disassemble and inspect the shaft interface before each test.
- **Guard.** Panels, pull, coded target and switch reserve space. A screen that pulls forward cannot alone prevent opening during coast-down or hot discharge. The drawing leaves access from above and behind. Independently validated latching, fixed guarding, hot-part enclosure, steam routing, cup-presence sensing, tip protection and positive verification of stopped motion are unresolved. Cables, connectors, safety devices, limit switches, controller enclosure and fastener schedules are outside this drawing.
- **Prints.** Only the [left](rear_cable_cover_-1.stl) and [right](rear_cable_cover_1.stl) cosmetic rear covers are exported for dry, unpowered fit checks. Each is 48 × 12 × 72 with two 3.6 clearance holes on 60 centres, in assembly coordinates. Reorient the flat rear face on the print bed. No printed part is intended for food, liquid, condensate, heat containment, electrical isolation, structural support or guarding.

## What the checks prove

[check.py](check.py) validates the source solids and compares positive intersection volumes at both end positions. It then sweeps conservative bounding prisms through the continuous lift stroke, using a cylindrical wire-head envelope and the spindle bore through the nut. The straight discharge checks reserve vertical cylinders of radius 6 and 4 down to the floor with the gate omitted. The moving head clears both throughout its stroke. Real falling powder can spread and water can deflect. Test both with a transparent surrogate cup before relying on the nominal 3.47 and 5.47 rim margins.

With the front screen removed and the head parked, the script checks a straight forward cup withdrawal with 2 extra vertical clearance and a separate drawer withdrawal. It reopens the STEP and compares solid count, envelope and volume. These tests omit actuator internals, incidental hardware, access for hands and tools, production tolerances and deflection. Re-run them with actual supplier geometry.

## Reproduce

From this directory with Python 3.12, install the dependencies into an isolated environment and run the following commands. The model and checks need only CadQuery. Rendering uses CPU rasterization and Matplotlib's bundled DejaVu Sans font.

```sh
python -m pip install -r requirements.txt
python machine.py
python check.py
python render.py
```

Changing a layout requires reviewing the independent acceptance dimensions in the check script and dimension labels in the sheet. Only release updated geometry with a passing report and a visual review of the rendering.

## Build environment audit

The existing workstation CAD environment reported advisories for filelock 4.2.10 and Pillow 13.0.0. It was left unchanged. Use an isolated environment and audit the resolved versions. Avoid filelock below 4.3.0 if present. The supplied sheet was generated with Pillow 13.0.0. The [Pillow advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) concerns ImageMath integer division and modulo. The optional renderer uses neither operation and takes geometry from this repository. Prefer a patched release when available. Opening the supplied sheet or STEP does not require running the Python tools.
