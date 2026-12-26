# Matcha machine

A countertop prototype that measures loose matcha, heats a small batch of water and whisks one cup. **The design runs in simulation. No physical machine has been built or cleared for use.**

![Dimensioned mechanical concept with powder cassette, retractable whisk and gravity-fed kettle](cad/overview.png)

[Offline cycle simulator](docs/simulator.html) · [STEP assembly](cad/machine.step) · [Design decisions](docs/DESIGN.md) · [Research and reviews](docs/research/README.md) · [Bench plan](docs/BENCH.md)

## Start on the bench

**Build the [dry practice jig](cad/rev04/JIG.md) first.** Four printable parts, four screws and four nuts let you check the assembly before buying a sensor. It is for light inert loads only.

The [first physical setup](docs/prototype/BENCH-KIT.md) lists exact models for separate dry and cold measurements and an optional intact US kettle for a manual comparison. These are independent instruments. The automatic machine below is the simulation reference.

## Try a brew

Download [simulator.html](https://raw.githubusercontent.com/arushis1212/matchamachine/main/docs/simulator.html) and open the saved file in a modern browser with WebAssembly enabled. Everything runs locally. Select **Replay**, jump to a stage or export the full trace as CSV. Select **Chilled** for an 8 °C inlet with the heater disabled. In the hot recipe, change the vessel to **238 g CAD shell**, then **CAD · narrow bond** to see why heater contact matters. Try **CAD · 222 g cup** to see a start rejection from the [load budget](cad/loads.md). Select **Valve stuck open** to see what happens after power is cut.

## What passed and what failed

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
- [Mechanical study](cad/README.md) includes parametric CadQuery sources, STEP, dry-fit cable cover STLs and [clearance results](cad/clearance.txt). Envelope with catch pan is 330 × 252 × 344 mm.
- [Hardware review](docs/HARDWARE.md), [functional wiring diagram](docs/wiring.svg) and [40-line parts list](docs/bom.csv). The $3,208.90 planning total includes $3,076 in unquoted allowances. It is not a purchase quote.
- [C++17 controller](firmware/core/brew.cpp), [plant model](sim/machine.cpp) and [Pico diagnostics and three-channel logger](firmware/pico/README.md). Neither image drives actuators.
- [Scale and dose checks](tools/metrology/README.md) and [thermal calibration](tools/thermal/README.md) work offline on separate instrument records. Only synthetic data have been tested.
- [Guard release review](tools/access/README.md) checks whether each simulated terminal state and each combination of release conditions should keep the front locked.
- [Bench protocol](docs/BENCH.md) and [blank trial log](docs/trials.csv) separate future measurements from simulation output.

## Run the checks

Use a C++17 compiler with AddressSanitizer and UndefinedBehaviorSanitizer, make, Python 3.9+ and Node.js 20 or newer. From the project root run

```sh
npm ci --ignore-scripts
make check
make study screen
```

`make check` runs native tests, the published WebAssembly replay, offline instrument and guard checks, the HX711 device tests and package consistency checks. It needs no Docker image or Pico boot ROM. The replay compares the page, a digest of the embedded module and its C++ inputs, and every scenario row. This detects accidental drift. It cannot establish the origin of the binary. Rebuild after C++ changes.

The full build also uses Docker. If the existing `matcha-build` image is available, skip the first command. The image build needs internet access. The subsequent compilation runs offline.

```sh
docker build -t matcha-build tools
docker run --rm --network none -v "$PWD":/work -w /work matcha-build make embedded
node web/build.mjs
npm run test:emulator
python3 tools/check_package.py
```

The emulator downloads and checksum-checks the Raspberry Pi boot ROM on first run. It runs a watchdog test and a diagnostic Pico binary with three pulse-level HX711 models. Six signed readings are checked separately from the accelerated closed-loop simulation. A separate logger test checks raw counts, rail values and two kinds of signal loss. No flashing is required. See [CAD instructions](cad/README.md#reproduce) for separate Python dependencies and [handoff](HANDOFF.md) for remaining work.
