# Dry load-cell practice jig

Build the mechanical mock-up first. Four prints, four screws and four nuts let you check the two support faces, screw lengths and free-end clearance with **no electronics**. Swap the printed beam for one 100 g sensor only after verifying its holes. Use inert, room-temperature test pieces. No food, water, power wiring, motors or heaters belong on this jig.

![Dry jig, exploded stack and mounting dimensions](jig.png)

## Files and materials

[Assembled STEP](jig.step) · [Parametric source](jig.py) · [Geometry tests](jig_test.py) · [Drawing source](jig_view.py)

Print the following files once each in millimetres, at 100% scale. The files already sit on their intended print faces. The STEP shows the purchased beam as a simplified rectangular envelope, with the fixed threads represented at nominal diameter. The dummy STL has clearance holes instead.

| File | Outside dimensions in mm | What to inspect |
|---|---|---|
| [Base](jig_base.stl) | 100 × 60 × 10 including the raised pad | Flat underside, open lead slots, clear underside head pocket |
| [Pan](jig_pan.stl) | Ø36 × 10.4 including the raised pad | Print with head pocket toward the bed, clean bridges without damaging the screw seats |
| [Lift-off cap](jig_cap.stl) | Ø41 × 6.2 | Print smooth face down, Ø37 recess fits over pan |
| [Practice beam](jig_dummy.stl) | 47 × 12 × 6 | Fit only, no transducer or stiffness simulation |

Proposed starting point for a dry PLA print is a 0.4 mm nozzle, 0.2 mm layers, four perimeters and solid local infill at the pads and screw seats. The recessed heads share a 7 × 13 mm rounded pocket, 3.6 mm deep, so check the short bridges in the slicer. Verify Ø3.4 through holes in plastic, clean stringing and measure the actual print. Discard bowed or cracked parts. No printer or material has been qualified.

| Hardware | With printed beam | With purchased sensor | Nominal specification |
|---|---:|---:|---|
| Accu [SSCF-M3-16-A2](https://www.accu.co.uk/metric-cap-head-screws/3822-SSCF-M3-16-A2) | 4 | 2 | M3 × 0.5, length 16 under the head |
| Accu [SSCF-M3-10-A2](https://www.accu.co.uk/metric-cap-head-screws/3819-SSCF-M3-10-A2) | 0 | 2 | M3 × 0.5, length 10 under the head |
| Accu [HPN-M3-A2](https://www.accu.co.uk/hexagon-nuts/7888-HPN-M3-A2) | 4 | 2 | M3 × 0.5, hexagon 5.5 across flats, 2.4 high |
| SparkFun [SEN-14727](https://www.sparkfun.com/mini-load-cell-100g-straight-bar-tal221.html) | 0 | 1 | TAL221, 100 g version, 110 mm leads, $14.50 listing |

Use a 2.5 mm hex key and a thin 5.5 mm open-end wrench. Both screw sizes have a Ø5.5 × 3 head. Wider heads or washers can interfere at the 6 mm pitch. Prices checked 26 December 2026 UTC. The supplier showed conflicting stock and backorder messages. [Mouser 474-SEN-14727](https://eu.mouser.com/en/ProductDetail/SparkFun/SEN-14727?qs=w%2Fv1CP2dgqpUnthob2EAEQ%3D%3D) is another listing. Verify availability and drawing before ordering.

## Assembly and inspection

1. **Check the sensor pattern.** The [TAL221 supplier drawing, p. 1](https://cdn.sparkfun.com/assets/9/9/a/f/3/TAL221.pdf) shows two M3 threads at the wired end and two Ø3.2 holes at the free end. The store description calls all four M3 through holes. Check the actual part before committing to this stack. Hole centers are 40 mm apart along the beam and 6 mm apart across it, each pair 3.5 mm from its nearest end. Stop if the pattern, thread, lead exit or load-direction marking differs. Never drill the sensor.
2. **Attach the pan first.** On the free end, seat the 6 × 12 mm raised pad over the hole pair. Pass two M3 × 16 screws down through the shared pocket and beam. Seat two nuts underneath, adjacent flats parallel. The nuts are only 0.5 mm apart. Hold each nut in alignment while turning its screw. Secure evenly without bending the beam or squeezing the center section. Confirm fastener torque with the sensor supplier. The nominal stack below each head is 6.8 mm of plastic, 6 mm of beam and 2.4 mm of nut. About 0.8 mm of thread projects.
3. **Attach the opposite end to the base.** The base pad bears on the underside at the lead end. With the dummy, pass two M3 × 16 screws upward from below and retain them with two nuts above. With a verified threaded sensor, use only M3 × 10 from below for 3.6 mm nominal engagement after the 6.4 mm plastic stack. Keep the sensor mark oriented for a downward load on the pan. Do not trap the leads. The optional base slots can retain a loose cable loop on the fixed side. Keep the center and moving end free. This follows the [two-plate mounting arrangement](https://learn.sparkfun.com/tutorials/load-cell-amplifier-hx711-breakout-hookup-guide).
4. **Inspect without load.** The base stands flat, with both fixed heads recessed 0.6 mm. The moving screw tips sit 1.2 mm above the base. The pan underside is 3.8 mm above the neutral beam envelope away from its mounting pad. Check gaps physically with the real assembly. Set the cap over the pan and ensure it sits flat and lifts freely. Its top is 28.8 mm above the bench. There is no calibrated overload stop.
5. **Practice with light, centered pieces.** The solid plastic pan and cap at an assumed 1.30 g/cm³ plus two free screws and nuts total an estimated **16.96 g**. Weigh them independently. Limit this exercise to a measured moving assembly below 20 g and a test piece of at most 20 g, below 40 g gross. The dummy is for fit only. Never press down, drop a mass or mount a cup. Stop on contact, slip, rocking, unexpected deflection or lead tension.

## Optional raw-data exercise

The single-channel part for an independently reviewed sensor setup is SparkFun [SEN-13879 HX711](https://www.sparkfun.com/sparkfun-load-cell-amplifier-hx711.html), listed at $4.95, or **$19.45** with the sensor before prints, fasteners, Pico and data equipment. The mechanical model excludes electronics. The separate [Pico logger](../../firmware/pico/README.md) identifies its cup input as GP2 DOUT and GP3 PD_SCK. A one-channel trial should show raw signed counts for `cup` and recurring blank timeout rows for the two absent devices. Preserve those rows. Distinguish the sign of the observed changes, timing and return to baseline from calibration in grams.

For a practice trace try 0, 1, 2, 5, 10 and 20 g, then reverse the order, allowing each reading to settle. Keep the original zero and record the independently measured load and timestamps. Repeat after reseating. At 100 g capacity, the [manufacturer table](https://cdn.sparkfun.com/assets/9/9/a/f/3/TAL221.pdf) permits **±0.05 g repeatability**, ±0.05 g hysteresis and ±0.05 g creep in three minutes. Each exceeds the 0.03 g small-change allocation. Operating range is −10 to 40 °C. A clean trace does not validate cup or cassette dosing. For physical measurement work use the [independent station](../../docs/prototype/BENCH-KIT.md) and [precision instrument review](../../docs/research/scale-parts.md).

## Reproduce and check

With [the CAD dependencies](../requirements.txt) installed, run from `cad/`

```sh
python -B rev04/jig.py
python -B rev04/jig_test.py
python -B rev04/jig_view.py
```

The five tests check hole gauges, fit and fastener clearance in both configurations, the STEP round trip, closure and volume of all four STL meshes and the moving mass estimate. They do not measure print tolerance, deflection, thread strength, creep or accuracy.
