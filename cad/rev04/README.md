# 04B · Mechanical fit review

For the deeper, single-module inquiry and additional probe space see [04C](CUSTOM.md). This page preserves the two-film comparison.

**Build the [dry jig](JIG.md) separately.** Use the assembly below to check space and loads with suppliers. Keep it disconnected. The [two-film heater study](../../docs/prototype/HEAT-TEST.md) failed at nominal power. No parts in this assembly have been cleared for powered operation or food service.

![Interior view and dry-side heater footprint](layout.png)

[STEP assembly](layout.step) · [Checked dimensions](checks.txt) · [External control cabinet](CABINET.md) · [Independent bench instruments](../../docs/prototype/BENCH-KIT.md)

The original 330 × 252 mm base cannot accommodate the selected measurement hardware. This laboratory layout reserves **680 W × 510 D mm** for the base, **595 D** with the front stop and **546 H** with the roof. It excludes bench clearance, cable service loops, outboard electronics, secondary containment and the separate cabinet. The STEP shows the head down. In the view above the front supports and skin are hidden, leaving the projected stop visible at left. The upright green block to the right of the whisk reserves the valve. Translucent volume above it reserves the vent.

## Measurement datums

Use millimetres, X right, Y rear, Z up. Zero is the underside of the base below the cup axis. Each cell sits on the base or its own fixed pedestal. No other station may support any of its load. [Scale drawings and data](../../docs/research/scale-parts.md#oem-route-if-automatic-integration-remains-necessary) govern.

| Station | Receptor X, Y | Base Z → load face Z | Adapter nominal envelope | Estimated adapter at 2.7 g/cm³ |
|---|---|---|---|---:|
| LC1 cup, Sartorius WZB1403-NC | 0, 0 | 12 → 111.5 | Ø90 × 3 | 51.53 g |
| LC3 dry cassette, WZB1403-NC | −175, −16 | 205 → 304.5 | 140 × 95 × 2.5, notched | 82.19 g |
| LC2 pan, A&D AD-4212C-3000 | 205, −16 | 118 → 216 | 70 × 70 × 4 | 52.84 g |

- The two 150 × 232 scale bodies place their Ø42 receptors 96.5 ±0.5 from the non-cable end, 99.5 ±1 high. Verify three M4 holes, 7 deep on Ø34 pitch circle, orientation, engagement and torque before detailing any plate. The plates leave 48.47 and 17.81 g respectively to the 100 g configured preload ceiling, including permanent hardware. Measure the cassette as load. Keep each external electronics module and matched cable paired.
- The cup rests at Z114.5 with rim at Z175.5. Weigh the actual removable cup separately. Neither this aluminum adapter nor the [old cup estimate](../loads.md) establishes the controller's 300 ±5 g assumption. Keep the whisk clear during precision measurements.
- LC2 includes an 80.5 × 254 feet allowance and a 59 × 231 body. Its axis is 46 from the body front. Z216 includes the original pan envelope. The extra plate is a height and mass allowance. For a replacement on the retained support, remove the stock pan, verify the 30 square pattern, four M4 × 0.7 locations and 6 mm screw limit in the A&D drawing, then recalculate Z and all clearances. Do not stack two pans. Keep thermal isolation and all service forces in the calibration.
- **Moment can rule out the valve.** A hypothetical 150 g mass at the outlet axis, 140 mm from LC2, consumes 0.206 N·m of its 0.3 N·m eccentric limit. A single 219 g load at this offset would exceed the limit by itself. Sum the actual three-dimensional moments including the bracket, piping, water movement and cable forces. The drawing omits the valve support. A frame-mounted valve would introduce inlet loads on the scale. Neither arrangement has met the measurement budget. The warm cell must stay within its environment limits including ≤40 °C and no condensation.

## Pan, valve and afterflow

The vented pan is a mathematical shell with 110 square internal floor, 18 deep walls and 0.5 nominal gauge. The floor centre is Z270, pitched up 3° to the right. The two dry-side [3326100 envelopes](../../docs/research/integrated-parts.md) each span 100 × 50 × 1.6. Their centres are ±26 in local Y. The two 2 mm support strips lie outside the film edges. The floor has no holes through the bonds. A 12 wide × 2 high slot with a 0.5 sill leaves the low side. Bend radii, joints, flatness, probe and lead bulges, retention, installation tools and seal paths remain unresolved.

The [Müller 46.008.101 drawing, p. 2](https://www.akmueller.de/fileadmin/akmueller/products_import/datasheets/46_008_101_en.pdf#page=2) shows a 115 high body, downward outlet and upright coil. The original Ø20 × 18 valve reservation was discarded. Allow X35–120, Y−41 to +9, Z216–336. Inlet faces +X. Outlet centre X65, Y−16. The **48 mm inlet height above the tip is estimated from drawing scale**. The optional 240 above inlet would reach Z504, leaving 36 to the underside of the roof. Confirm all dimensions, connector space and vent termination. The rectangular clearances and solid inlet and tail are rough envelopes only. The nominal inlet has very little fall. A real barb, hose bend, vent or cable could invalidate the layout.

| Ideal static screen | Calculated result | Limitation |
|---|---|---|
| 80 g initial water | 9.494 mm low side, 3.729 high, 8.506 freeboard | Assumes 1 g/mL and a rigid, level bench |
| 70 g proposed minimum during heat | 2.903 mm high side, 3.16 at uphill heater edge | A 6 mm probe may emerge. The legacy 60 g level signal cannot enforce this limit |
| 20 g remaining | 4.365 mm low side, uphill end dry | No heating during or after discharge |
| 80 → 20 g through slot, assumed discharge coefficient 0.65 | 12.080 s with no extra head, 4.317 s with 35 mm extra head | Extra head presumes a continuously flooded line. The vent can break that assumption |

The [32 drainage scenarios](drain.csv) integrate an ideal free jet over the wetted slot in 0.1 mL steps. Neither branch models the actual valve. The roughly 42.15 mm slanted downstream segment alone could hold **2.12 mL** at an assumed 8 mm bore, already above the one-sided 2 g tolerance if all of it drains unexpectedly. DN8 does not establish this bore. Measure carryover, shutoff delay, priming, leak rate, vent behavior, cold and hot flow curves, cleaning retention and worst discharge after a stuck-open fault. Prefer a short seat-to-cup path or move to independent preportioning if the bias and spread cannot be controlled.

## Access and protection

The front cutout is 210 × 84. The [6K000016 lock and actuator](../../docs/research/safety-parts.md) have separate, **unmated** envelopes with a 5 mm gap. The linkage, bracket and 400453 stop station are clearance studies. No retention load, latch stroke, escape path, reach protection, steam barrier, stopping distance or door sweep was validated. A bistable lock can stay unlocked after loss of power. Exclude entrapment. The two signals on this one lock cannot substitute for two physically independent pins in the [earlier access checks](../../tools/access/README.md). Keep the old checks separate until the architecture and evidence requirements are reviewed.

The nominal brake space is Ø32 × 14. A holding brake does not validate a powered stop or suspended load. Confirm hub and shaft fit, load, fall arrest, brake controller and independent park retention. The legacy feeder and head geometries show position only. No drive train, support stiffness, hygienic joints, splash control, full spill tray, low/high probes, harness or qualified barrier actuator is detailed. Do not infer containment from the larger base.

## Reproduce

Use an isolated environment with [CAD dependencies](../requirements.txt). Run from this directory, with assertions enabled.

```sh
python -B layout.py
python -B verify.py
python -B view.py
python -B drain.py
python -B cabinet.py --check
python -B jig_test.py
```

[Assembly source](layout.py) · [Collision and STEP checks](verify.py) · [Drawing source](view.py) · [Drain model](drain.py)

The check reimports 141 solids from 93 component records, compares volume, tests pairwise overlap above 0.001 mm³ at both lift stops and checks simplified swept volumes for 70 mm head travel and 135 mm shutter travel. A 176 mm withdrawal gauge clears after a 2 mm lift with the hatch completely removed. These nominal tests omit tolerance stacks, deflection, loose hardware, partial latch positions, hoses and human access.
