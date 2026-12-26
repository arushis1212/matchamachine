# Handoff · 26 December 2026

## Revision 04 status

Use the [current build guide](docs/prototype/README.md) and [04C STEP review](cad/rev04/CUSTOM.md). The [jig](cad/rev04/JIG.md) is the first print. The [bench station](docs/prototype/BENCH-KIT.md) permits independent measurements. No physical results have been recorded. The [29-line schedule](docs/prototype/parts.csv) separates the discarded films, inquiry items, alternatives and price gaps. The [custom vessel study](docs/prototype/VESSEL.md) is a specification aid. The [inquiry](docs/HEATER-RFQ.md) is unsent.

Before integration obtain actual mass and moment data, digital scale traces, drain and post-stop inventory, qualified independent interruption and level detection, verified load retention and guard access. No standstill or latch proof has been ported to the new layout. Regenerate with `make films vessel` and run `make check`. The notes below describe revision 03.

## Revision 03 simulation baseline

Start with the [README](README.md) for build commands, [design](docs/DESIGN.md) for the control sequence and [test results](docs/RESULTS.md) for failure cases. The earlier preliminary handoff is preserved in Git. The [evidence reviews](docs/research/README.md) supersede its working ideas. No physical prototype, taste tests, supplier approvals or safety certification exist.

## What works

- The same controller runs in sanitized native tests, a standalone WebAssembly viewer and a Pico diagnostic image. Its demands terminate in a model. A separate [scale logger](firmware/pico/README.md) records uncalibrated readings with independent channel timeouts. The existing smoke program is a separate intentional watchdog hang.
- The assembly reopens as 165 solids across 117 components. The mechanical tests check nominal clearances, interference, withdrawal, the lift stroke and theoretical containment. For this earlier geometry, only dry rear covers have STL files.
- The model separates true mass and stream temperature from the signals the controller sees. A completed run can fail the delivery goals. Chilled mode assumes a physically open heat branch and supplied chilled water. The [study runner](tools/study/thermal.cpp) and [browser builder](web/build.mjs) regenerate the tables.

## Next engineering decisions

1. **Metrology first.** On a disconnected fixture, weigh the actual cup, cradle, kettle, actuator and hose loads. The 300 g cup and 450 g cassette baselines are model parameters. The [load budget](cad/loads.md) shows why they cannot be inferred from the current geometry. Evaluate a calibrated reference balance and all three installed cells against [stage 2](docs/BENCH.md). If scale drift consumes the 0.10 g budget, replace the assembly or move powder to a separate low-capacity weigh station. Check material retained between stations.
2. **Hold heater procurement.** No qualified heater, direct DC interruption chain or validated thermal interface has been established. Obtain mass, contact area, watt density, real switching and fault ratings. The CAD-specific weak-coupling case fails. See the [screen](docs/RESULTS.md#heater-screen), [supplier review](docs/research/heater-options.md) and [unsent request](docs/HEATER-RFQ.md). Refit parameters from independent traces before evaluating another controller.
3. **Resolve mechanical access and containment.** The CAD now includes grip pads, a widened cup opening, guard pins, access barrier, brake, vent cowl and a park pin. Validate grip loads and temperatures, locking and reach, passive tool and axis retention, and dynamic containment with real parts. Resolve feed gearing, powder seals, valve volume and removable food-path interfaces from actual parts.
4. **Qualify in stages.** Follow [the bench plan](docs/BENCH.md). Implement the real-time pin adapter only after review of isolated loads, independent cutoffs, monitoring, commissioning and reset behavior. Never map simulator auto-start to physical hardware.
5. **Before distribution**, resolve the [prior-art flags](docs/research/prior-review.md), jurisdiction, supplier declarations and licensing. No project licence was selected. Retain third-party notices.

## Reproducibility

The last verification used macOS on Apple silicon, the local Colima Docker context and an existing compiler image. Use `docker --context colima` if required on that setup. The optional CAD environment was read without changing its packages. See the [build audit](cad/README.md#build-environment-audit). Study outputs are generated, while [trials.csv](docs/trials.csv) is intentionally blank.
