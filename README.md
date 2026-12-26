# Matcha machine

A single-serving matcha prototype with a removable feeder, weighed water and a retracting whisk. **Build the dry practice jig first. The automatic machine runs in simulation only.**

[Download dry build kit](https://raw.githubusercontent.com/arushis1212/matchamachine/main/docs/prototype/matcha-04-dry-kit.zip) · [Build guide](docs/prototype/README.md) · [Bench equipment](docs/prototype/bench.csv) · [Integrated candidates](docs/prototype/parts.csv) · [04C STEP](cad/rev04/custom.step) · [Simulator](docs/simulator.html)

![04C clearance study for a custom vessel and three independently supported weighing modules](cad/rev04/custom.png)

## What can be built now?

| Stage | Use | Status |
|---|---|---|
| [Dry scale jig](cad/rev04/JIG.md) | Four prints, four M3 screws and four nuts | Ready for a dry fit. No physical print has been tested |
| [04A independent measurements](docs/prototype/BENCH-KIT.md) | A&D EJ-123 and EJ-1202, cold transfer tests and an optional separate commercial kettle | [Blank measurement log](docs/prototype/measurements.csv) and [offline checks](tools/bench/README.md) |
| [04B catalog heater](cad/rev04/README.md) | Two 75 W films | Rejected after [0 of 32 nominal runs](docs/prototype/HEAT-TEST.md) met delivery |
| [04C automatic design](cad/rev04/CUSTOM.md) | Deeper custom vessel, OEM scales and [separate cabinet](cad/rev04/CABINET.md) | Unpowered fit study. [Supplier request](docs/HEATER-RFQ.md) unsent |

The [complete-vessel study](docs/prototype/VESSEL.md) identifies a narrow margin for heat lost in the outlet. There is no approved automatic heater, actuator wiring or food path. The [parts reviews](docs/research/README.md#physical-parts-review) explain why. The controls and results below preserve the earlier revision 03 as a reproducible comparison.

## Try a simulated brew

Download [simulator.html](https://raw.githubusercontent.com/arushis1212/matchamachine/main/docs/simulator.html) and open the saved file in a modern browser with WebAssembly enabled. Everything runs locally. Select **Replay**, jump to a stage or export the full trace as CSV. Select **Chilled** for an 8 °C inlet with the heater disabled. In the hot recipe, change the vessel to **238 g CAD shell**, then **CAD · narrow bond** to see why heater contact matters. Try **CAD · 222 g cup** to see a start rejection from the [load budget](cad/loads.md). Select **Valve stuck open** to see what happens after power is cut.

## Revision 03 simulation results

The [reference recipe](docs/research/preparation-science.md) uses 2 g sifted matcha, 60 mL of water at 80 °C and 15 seconds of hand whisking. The engineering case approximates that volume with 60 g and uses a powered steel head. Neither foam nor taste is modeled.

| Virtual test | Result |
|---|---|
| 90 g reference shell | 265.68 s, 1.978 g tea, 59.94 g water, 80.11 °C mean stream |
| Estimated 238 g CAD shell, unchanged heat transfer | 293.56 s, 32.22 kJ heater input |
| CAD shell, heat transfer scaled to the narrow contact area | Heater fault before pouring |
| Single scale shifts by ±0.15 g | Stops before filling. Coordinated shifts can still hide a 1.826 g dose |
| Chilled water with the CAD shell and narrow bond | 95.52 s, 12.51 °C mean stream, zero heater input |
| 64 operating combinations | All met modeled delivery goals within the tested range |
| 27 injected faults | All latched off commands. A jammed valve still discharged almost 80 g |

In the [heater screen](docs/RESULTS.md#heater-screen), no tested configuration passed every inlet, voltage and wall-capacity case. A [supplier comparison](docs/research/heater-options.md) leaves the heater and its protective devices on hold.

See [results and limitations](docs/RESULTS.md), [fault scenarios](docs/scenarios.csv) and [sensitivity study](docs/sensitivity.csv). The heater interface, protective chain and metrology remain open engineering problems. Do not fabricate a powered appliance from this concept.

## Engineering package

- [Seven research tracks and fact-checks](docs/research/README.md) cover products, prior art, preparation, powders, whisking, heating and hygiene. Unverified claims are excluded from requirements.
- [Revision 03 mechanical study](cad/README.md) includes parametric CadQuery sources, STEP, dry-fit cable cover STLs and [clearance results](cad/clearance.txt). Envelope with catch pan is 330 × 252 × 344 mm.
- [Revision 03 hardware review](docs/HARDWARE.md), [functional wiring diagram](docs/wiring.svg) and [40-line parts list](docs/bom.csv). The $3,208.90 planning total includes $3,076 in unquoted allowances. It is not a purchase quote.
- [C++17 controller](firmware/core/brew.cpp), [plant model](sim/machine.cpp) and [Pico diagnostics and three-channel logger](firmware/pico/README.md). Neither image drives actuators.
- [Scale and dose checks](tools/metrology/README.md) and [thermal calibration](tools/thermal/README.md) work offline on separate instrument records. Only synthetic data have been tested.
- [Guard release review](tools/access/README.md) checks whether each simulated terminal state and each combination of release conditions should keep the front locked.
- [Bench protocol](docs/BENCH.md) and [blank trial log](docs/trials.csv) separate future measurements from simulation output.

## Run the checks

Use a C++17 compiler with AddressSanitizer and UndefinedBehaviorSanitizer, make, Python 3.9+ and Node.js 20 or newer. From the project root run

```sh
npm ci --ignore-scripts
make check
make study screen films vessel
make dry-kit
```

`make dry-kit` needs only Python 3.9+ and bundles the four prints, drawing, STEP and hardware guide in `docs/prototype/matcha-04-dry-kit.zip`.

`make check` runs the native tests, published WebAssembly replay, offline instrument and guard checks, HX711 device tests, cabinet spacing and package consistency checks. It needs no Docker image or Pico boot ROM. The replay compares the page, a digest of the embedded module and its C++ inputs, and every scenario row. Rebuild after C++ changes. The study targets regenerate the CSV results. Run [separate CAD checks](cad/rev04/CUSTOM.md#regenerate-from-this-directory) with the optional modeling dependencies.

The full build also uses Docker. If the existing `matcha-build` image is available, skip the first command. The image build needs internet access. The subsequent compilation runs offline.

```sh
docker build -t matcha-build tools
docker run --rm --network none -v "$PWD":/work -w /work matcha-build make embedded
node web/build.mjs
npm run test:emulator
python3 tools/check_package.py
```

The emulator downloads and checksum-checks the Raspberry Pi boot ROM on first run. It runs a watchdog test and a diagnostic Pico binary with three pulse-level HX711 models. Six signed readings are checked separately from the accelerated closed-loop simulation. A separate logger test checks raw counts, rail values and two kinds of signal loss. No flashing is required. See [CAD instructions](cad/README.md#reproduce) for separate Python dependencies and [handoff](HANDOFF.md) for remaining work.
