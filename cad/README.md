# Mechanical layout · concept 03

**Archived geometry for the simulation.** Use the [dry jig](rev04/JIG.md), [04C fit review](rev04/CUSTOM.md) and [cabinet](rev04/CABINET.md) for current mechanical work.

![Dimensioned front and raised-head views of the proposed matcha brewer](overview.png)

[STEP assembly](machine.step) · [Geometric test results](clearance.txt) · [Parametric source](machine.py) · [Design rationale](../docs/DESIGN.md)

This is a packaging model for mechanical review. The STEP opens with the whisk down, front pinned, overhead access barrier retracted and powder shutter closed. The large view shows the fill position. The cup section illustrates a nominal 60 mL water level. Dimensions are in millimetres. **Do not fabricate a heated or powered machine from these files.**

## Layout and load paths

The origin is directly below the cup centre on the bottom of the chassis. +X is right, +Y is rearward and +Z is up. The work surface under the secondary pan is Z = −23. The main base including controls spans 296 × 218 and the top of the mast is Z = 315. The top of the removable roof is Z = 321. Allow 330 × 252 × 344 including the pan, plus access space at the front, rear and top.

| Element | Nominal geometry | Reason to check |
|---|---|---|
| Cup | 80 ID, 82 OD, 60 deep, interior floor Z53, lip Z113 | Removable stainless vessel with two opposed grip pads spanning 144. Confirm docking, tare and installed height with the complete cup. |
| Weigh bridge | Two rails support a 3 thick bridge. The central drip drawer runs underneath. | The cup stands on a 90 diameter platform. Only its pad loads the free end of the beam. Keep drawer, walls, wiring and lift mechanically separate from the weighed assembly. |
| Lift | Single rear screw with paired guides. Axis X0 Y8. Stroke 70. | A single carriage avoids synchronizing two screw motors. The 40 diameter spring head has 5 floor clearance down, 15 above the rim up and 12 to the nearest inner wall. Verify flex, runout and stop tolerances. |
| Powder path | X−26 Y−16, nominal 12 bore. Upright 36 ID hopper with 41 depth before throat and stirrer clearance, about 42 mL gross. | One dry, removable charge cassette. Keep all contact surfaces accessible. The flat transition and central throat are candidates for bridge tests. |
| Water path | X26 Y−16, nozzle end Z133. Side take-off centre Z175, 4 above kettle floor. | The kettle, gravity tube and normally closed valve travel together on the second scale. Route supply and signal leads with compliant loops. Measure retained water and valve tail independently. |
| Tanks | Kettle X86 Y−16, reservoir X98 Y53. Both 56 ID, design fill limits 150 mL each. | The kettle has 67 internal depth and the reservoir 69. This allows modest space above the nominal fill, subject to displacement by fittings. Cold pump space Ø36 × 80. Open discharge above a lid inlet and separate vent prevent a rigid feed connection to the scale. |
| Catchment | Separate 330 × 252 stainless pan, 18 internal depth. | At 10 depth the static volume exceeds 790 mL after subtracting feet. This reserves 8 of freeboard. Full nominal stores plus the 60 mL serving total 360 mL. Test actual leak trajectories, slopes, splashes, obstruction and slosh. There is no claim that liquid will reach the pan or remain contained. |

The third cell sits under the complete dry-side deck, including hopper, screw, motor, screen, shutter actuator and blade. The rear pillar ends at Z128, carrying the new lower deck. The upper deck starts at Z146 and contacts the lower structure only through the cell and its opposed pads. Compare its settled mass loss with the cup's settled gain after closure. If powder leaves the cassette but misses the cup, these quantities can disagree. Material retained inside the weighed path, scale drift and correlated vibration can still conceal an error. Route every moving cable with a strain-relieved service loop. A rigid reaction link or external gate drive would invalidate the loss reading.

See the [supported load budget](loads.md) before using any tare assumptions.

All three cell positions use the 47 × 12 × 6 envelope from [TAL221, dimensions drawing](https://cdn.sparkfun.com/assets/9/9/a/f/3/TAL221.pdf). The 1 kg rating includes all attached hardware, tubing loads and dynamic reactions. The model omits the holes, overload stops, thermal breaks and wiring. Match pads and fasteners to the purchased part. Weigh the complete fixture before setting firmware thresholds. Validate off-axis moment, temperature at each cell and drift. See [powder review](../docs/research/powder-review.md).

## What the solids represent

- **Dry cassette.** The screw has an 8 pitch, 10 core diameter, 12.4 flight diameter and nominal 0.9 flight thickness in a 13 bore. The annular swept volume between turns is approximately π × (6.2² − 5²) × (8 − 0.9) = 300 mm³. This is a displacement estimate. Leakage, packing and incomplete filling govern the dose. The sieve disc stands for a purchased 0.6 mm opening screen. Below it a 20 × 20 × 2 blade slides 18 to the left inside a retaining shoe. Its edge retracts to X−34, leaving 2 horizontal clearance to the 12 bore. The model reserves travel for the actuator stem and illustrates a closed seat. Specify and test the return spring, drive linkage, actual seal, powder clearance and independent closed indication. Keep the external actuator on the weighed deck. The wiper, stirrer and couplings require detail design.
- **Heat and water.** The model reserves an 11 high bond area 11–22 above the kettle floor. The adjacent 50 high assembly represents spreading and insulation. At 200 W, concentrating heat into that bond alone gives roughly 9.65 W/cm². The Ø60 × 69 outer kettle around a Ø56 × 67 cavity is a packaging envelope. If made entirely from stainless steel at an assumed 7.9 g/cm³, that shell would weigh about 238 g versus the simulator’s 90 g wall. Refit the model to measured mass, heat capacity, coupling and losses before using time predictions. No suitability, heat transfer or insulation rating has been established. An 80 mL static charge is about 32.5 deep. During discharge the heater must remain de-energized. Account for residual heat, probe immersion, scale drift and complete controlled drainage. Pipe solids mark outside routing. They have no fluid bores, bend qualification or valve internals. See [thermal review](../docs/research/thermal-review.md).
- **Whisk.** The thin loops illustrate sections around a spring core. They do not describe how to wind, join, retain or balance a real food-contact whisk. Use a purchased assembly and obtain rated speed, load and retention data. Disassemble and inspect the shaft interface before each test.
- **Guard.** Full-height sides, rear panel, front surround, upper wet bay and service roof surround the mechanism. Four side slots and a rear slot in the chassis offer spill paths to the secondary pan. The vent cowl hangs 4 above the kettle lid. It stays off the scale. Its capture efficiency, condensate collection, steam direction, access through the vent and resistance to blockage are untested. The wet partition does not seal the hot outlet and cold tube penetrations. Keep the upper panels independently secured and inaccessible until isolated and cool. The transparent material is illustrative.
- **Prints.** Only the [left](rear_cable_cover_-1.stl) and [right](rear_cable_cover_1.stl) cosmetic rear covers are exported for dry, unpowered fit checks. Each is 48 × 12 × 72 with two 3.6 clearance holes on 60 centres, in assembly coordinates. Reorient the flat rear face on the print bed. No printed part is intended for food, liquid, condensate, heat containment, electrical isolation, structural support or guarding.

## The two shutters and access sequence

The **powder shutter** closes the dry outlet. The **access barrier** covers the 78 × 60 opening above the cup. These are separate mechanisms. See [the enclosure and lock geometry](shielding.py) and [motion checks](motion.py).

| Stage | Required mechanical state |
|---|---|
| Cup access | With the whisk stopped, raised and mechanically secured, the 90 × 78 barrier sits above the opening at Z123–125. It covers both streams as well as the head. The parked head's underside is Z128. The resulting 3 gap needs a tolerance and deflection check. |
| Seat and secure | Fit the front screen and confirm its coded target. Two Ø6 bolts engage the tongues at X±108, Y−55. Require separate confirmation of both pins and all fixed guards. The target alone cannot establish lock engagement. |
| Prepare for the modeled cycle | Keep the front locked. Retract the access barrier **89 left** and prove the open limit before any powder, water or head travel. Confirm independent lift support and withdraw the carriage pin. The controller assumes this precondition. The guard mechanism is outside its modeled cycle. |
| Run | The access barrier stays fully retracted. The closed powder shutter only retracts for dosing. The hot valve stays shut during dosing. Require discharge to stop before lowering the tool. |
| Stop and park | Confirm zero rotation independently before raising. Keep the front locked. At the upper endpoint the slide's transverse bore aligns with a Ø5.5 pin. Its 16 stroke inserts it from X−38 to X−22. The nominal engagement past the carriage edge is 11. A separate spring-applied brake envelope is reserved around the spindle for retention elsewhere on the stroke. |
| Separate release request | After verifying independent isolation, standstill, mechanical parking, no flow and safe access conditions, close the barrier and confirm its endpoint with the front still locked. Only a separate reviewed release mechanism can then lower the two front bolts 22 and allow a straight screen pull. There is **no automatic unlocking**. Uncertain state, obstruction or power loss must leave access inhibited. |

No claim of a rated protective function follows from this sequence. A retained shell, monitored lock, independent brake and anti-drop system, power isolation for service, cup-presence sensing, anti-tip stability, pressure-free venting, fault behavior and lock release under residual heat still require engineering and test. Pins, drive bodies, guides and brake represent space and travel only. Fasteners, sensors, actuating springs, wiring, drive sizing and strength calculations are incomplete. The barrier cannot contain a stuck-open valve. Do not rely on it as a fluid seal or a catcher for a falling lift.

## Cup extraction

The previous arrangement left only 5 between each side of the bare cup and the lock bodies. The new 234 opening moves both locks outward, leaving **192 clear between them**. The two broad grip pads face left and right and stay on the removable cup. They span 144 overall, leaving 24 on each side at the narrowest point. Their lower edges are at Z74 and top faces at Z94. Each incorporates a short outer lip to locate the fingers. The 82 outer diameter of the vessel, rim, platform and fluid paths have not moved.

The grips meet the cup through short curved standoffs. Their material, attachment, thermal performance and life are unresolved. Specify cleanable, thermally isolated bought components and validate the complete assembly under the required loads. No printed handle is supplied. The cup's tare must include both grips and their attachments. Verify it against the controller's admitted mass window with a traceable balance.

The disconnected fit test reserves a centred 176 wide corridor above the scale platform. This leaves 16 outside each grip within the gauge and a further 8 on each side to the locks. After unlocking and removing the screen under the separate safe-access conditions above, the proposed motion is a balanced two-sided grasp, a 2 vertical lift and a straight forward pull. This leaves 5 to the overhead deck. The 120 wide drawer exits separately below the cup.

Test a cold weighted mockup with intended users, insulation and gloves. Check grip purchase, fingertip clearance underneath the pads, visibility, one-sided loading, spillage and return alignment. Measure hot surface temperatures, validate fastener retention and fatigue independently before considering any hot-use trial. The corridor is a geometric allowance, not an anthropometric guarantee.

## What the checks prove

[check.py](check.py) validates the source solids and compares positive intersection volumes at both end positions. It then sweeps conservative bounding prisms through the continuous lift stroke, using a cylindrical wire-head envelope and the spindle bore through the nut. The straight discharge checks reserve vertical cylinders of radius 6 and 4 down to the floor. A separate test moves the powder gate out of its bore. The moving head clears both throughout its stroke. Real falling powder can spread and water can deflect. Test both with a transparent surrogate cup before relying on the nominal 3.47 and 5.47 rim margins.

The interlock checks sweep the access barrier, powder blade, stem, front pins, screen tongues and parked carriage pin. They test for positive obstruction of an attempted screen pull and carriage descent with the associated pins engaged. They also verify nominal geometric coverage of both outlets and the whisk by the access barrier. They do not simulate force, control timing or sensor reliability.

The dry deck check reserves ±0.25 vertical displacement around the complete loaded assembly except at the intended beam contact. That allowance is a packaging target. Verify actual compliance, cross-axis motion, wire bias and insertion loads separately.

**Cold service access.** The dry chute's upward projection approaches the raised boom. Avoid depending on a straight vertical pull. The service study assumes the roof and cowl have been removed, the isolated external drive has been uncoupled and removed, and the screen can disengage from its seat. It checks a 24 lift from the open saddle, a 30 shift toward the vacant drive space and upward removal of the cartridge. The shutter assembly stays on the deck. The tank study assumes both pump lines have been disconnected and removed. Their disconnection, the motor extraction, release hardware and the kettle removal sequence remain unresolved. In particular the kettle outlet must detach or the wet divider must open for service. No service path may require work near live or hot components.

With the front screen removed and the head parked, the script checks that the gripped cup fits the extraction envelope and clears the closed overhead barrier, released front pins and stationary equipment. It checks the entire screen pull in reverse as a closure path, including the grips, and the drawer withdrawal separately. It reopens the STEP and compares solid count, envelope and volume. These tests omit actuator internals, incidental hardware, access for hands and tools, production tolerances and deflection. Re-run them with actual supplier geometry.

## Reproduce

From this directory with Python 3.12, install the dependencies into an isolated environment and run the following commands. The model and checks need only CadQuery. Rendering uses CPU rasterization and Matplotlib's bundled DejaVu Sans font.

```sh
python -m pip install -r requirements.txt
python machine.py
python check.py
python load_budget.py --check
python render.py
```

Changing a layout requires reviewing the independent acceptance dimensions in the check script and dimension labels in the sheet. Only release updated geometry with a passing report and a visual review of the rendering.

## Build environment audit

The existing workstation CAD environment reported advisories for filelock 4.2.10 and Pillow 13.0.0. It was left unchanged. Use an isolated environment and audit the resolved versions. Avoid filelock below 4.3.0 if present. The supplied sheet was generated with Pillow 13.0.0. The [Pillow advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) concerns ImageMath integer division and modulo. The optional renderer uses neither operation and takes geometry from this repository. Prefer a patched release when available. Opening the supplied sheet or STEP does not require running the Python tools.
