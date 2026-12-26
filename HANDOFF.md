# Handoff

Started 25 December 2026. This is an early stop, not a finished prototype. There is no chosen design, 3D model, parts
list, wiring or control program yet, and nothing physical has been built.

## The goal

Research, design and test a prototype of an automatic matcha machine: a coffee machine, but for matcha. The results go
in this repository.

## What is here

| Path | What it is | State |
|---|---|---|
| `firmware/core/ntc` | Turns a thermistor reading into a temperature, or into a fault if a wire is broken or shorted | Tested |
| `firmware/core/scale` | Filters the scale under the bowl: a quick weight, a steady weight, a "settled" flag, faults | Tested |
| `firmware/core/tmc2209` | Serial messages for TMC2209 stepper drivers: checksums, motor current, fault flags | Tested, never tried on a real driver |
| `tests/emulator/chip.mjs` | Runs a real Pico binary on an emulated RP2040, including watchdog resets | Tested with `tools/smoke` |
| `tests/emulator/devices/hx711.mjs` | A simulated HX711 scale chip, pulse by pulse | Tested alone, not yet wired to the emulated chip |
| `tools/Dockerfile` | Compilers for the Pico and for WebAssembly | Works |
| `sim/kettle.cpp`, `tests/unit/kettle_test.cpp` | Physics of the kettle, for testing the heater control against | Nine unit tests pass. Parameters are estimates. |
| `docs/research/` | Research notes with sources | Partial, see below |

The firmware modules are plain C++17 with no hardware calls. Each function takes the old state and returns a new one, so
the same code can run in tests, on the Pico and in a browser. The layer that talks to real pins has not been started.

The kettle simulator uses steps of at most 10 ms and assumes well-mixed water boiling at 100 °C.
Both water heat-transfer paths scale with fill below 50 g by default. This makes evaporation slow
as the water runs out. Start empty or drain the kettle for dry-heating tests. The exposed probe
tends toward room temperature by assumption. Validate these behaviors on a bench before relying on them.

Two original test assumptions changed. A 200 W heater supplies 12 kJ in a minute, less than the
12.8 kJ required to bring both dry components from 20 to 180 °C. The test checks the heater at
60 seconds and the wall at 80 seconds. Equal masses of 80 and 20 °C water mix to 50 °C in isolation.
With cold steel present the test accounts for energy transferred into the metal and room.

## Commands

The original toolchain ran on macOS with Apple silicon. The kettle update reran only the unit and device suites.

```bash
make test                  # 28 test cases, with memory and undefined-behaviour checks
npm install
npm run test:devices       # 11 tests of the simulated scale chip
docker build -t matcha-build tools        # about 12 minutes the first time
docker run --rm -v "$PWD":/work -w /work matcha-build \
  sh -c 'cmake -S tools/smoke -B build/smoke -G Ninja -DCMAKE_BUILD_TYPE=Release && ninja -C build/smoke'
npm run test:emulator      # needs the step above; downloads the Pico boot ROM once and checks it
```

`tools/smoke` is only a test program for the toolchain, not the machine's firmware.

WebAssembly was tried once with a throwaway file. `clang++ --target=wasm32-wasi -O2 -mexec-model=reactor
-fno-exceptions -fno-rtti` in the same container gave a module with no imports, so the core can run in a web page.

## Research

| Track | State |
|---|---|
| Existing machines and what owners say | Done: `docs/research/products-and-users.md` |
| Food contact, hygiene and cleaning | Done: `docs/research/food-contact-and-cleaning.md` |
| Matcha as a powder: flow, dosing, storage | Done: `docs/research/powder-handling.md` |
| Whisk motion, speed, torque and noise | Done: `docs/research/whisk-mechanism.md` |
| Patents and open-source builds | Stopped partway, no notes. Pages already opened are in `docs/research/unfinished-tracks-sources.md` |
| Preparation science: recipe, foam, taste | Same as above |
| Heating, pumps and electrical safety | Same as above |

**None of it has been fact-checked.** A second pass, in which two reviewers reopen the sources behind the numbers the
design depends on, was planned but never ran. The notes mark which sources were opened and which were only seen in
search results.

The full questions for all seven tracks, and the fact-check, are in `docs/research/research-workflow.js`. It is a
Claude Code workflow script, but it also reads as a plain list of questions.

## What the finished research says

- No home machine on sale takes any loose matcha powder and does the whole job: dose, sift, heat, whisk and rinse. The
  nearest is a café prototype, LouJi Pro V2.
- Cleaning is the best-documented complaint about existing machines, mostly because of their leaf mills.
- Three makers put liquid in before powder to avoid clumps. Steam near the powder is the biggest threat to it.
- Matcha will not flow by gravity, and its density nearly doubles when it packs, so it must be dosed by weight. The best
  supported doser is a stirred hopper feeding a small screw. Pushing powder through a mesh came second.
- A cheap 1 kg load cell can resolve 0.1 g, but it drifts with temperature and creeps after the bowl lands. Hanging the
  hopper on the load cell instead is worth trying.
- For the whisk, the notes back a multi-wire steel head 35 to 45 mm wide on a small 12 V DC motor (RS-385 class), set off
  centre and reversing every 1 to 3 seconds: slow to wet the powder, 1,500 to 2,500 rpm for 15 to 25 seconds, then slow.
- Buy the hot and wet parts in stainless steel, glass or silicone. 3D print only the structure and covers.
- Heat only what one drink needs, store the water cold, and let the hot path drain.
- Bamboo needs hand care and slow drying, so it does not suit a machine that rinses itself. Use a steel or moulded whisk.

## Working ideas

These were the first agent's ideas, not decisions. The research that would test several of them is unfinished.

- The bowl sits on a load cell, so one sensor weighs the powder and the water and notices a missing bowl.
- The sifter is also the doser: a wiper pushes powder through a mesh straight into the bowl until the weight is right.
  The finished powder research prefers a screw feeder.
- Order of work: a little cool water, then powder sifted onto it while the kettle heats, a gentle mix, then hot water and
  the fast whisk. That keeps steam away from the powder.
- Everything in the machine runs on 24 V from a bought power supply, with no mains wiring inside. The cost is speed:
  heating 60 g from 20 to 85 °C takes 16 kJ, so 80 s at 200 W before any losses.
- A stepper motor swings a real bamboo whisk back and forth several times a second, like a wrist. The finished research
  points the other way: a steel head on a DC motor, as described above.
- A heater cut-off that works without the software: a relay, a thermostat and a one-shot thermal fuse.

## A control board that seems to fit

The BIGTREETECH SKR Pico V1.0 is a 3D printer board with the same RP2040 chip as the emulator, four TMC2209 drivers, a
fused 24 V input, two heater outputs and two thermistor inputs. These notes come from the maker's
[pinout, schematic and manual](https://github.com/bigtreetech/SKR-Pico). It has not been bought or tried.

| Function | GPIO |
|---|---|
| Heater outputs HB, HE | 21, 23 |
| Fan outputs 1, 2, 3 | 17, 18, 20 |
| Thermistors THB, TH0 | 26, 27 |
| Steppers, as enable / step / direction | X 12/11/10, Y 7/6/5, Z 2/19/28, E 15/14/13 |
| Driver serial port, transmit / receive | 8, 9 (addresses X 0, Z 1, Y 2, E 3) |
| Endstops X, Y, Z, E0 | 4, 3, 25, 16 |
| Serial header, probe, servo, RGB light | 0 and 1, 22, 29, 24 |

- The thermistor inputs expect a 100k sensor and have a 4.7k pull-up. The defaults in `firmware/core/ntc.h` are for a 10k
  sensor and a 2.2k pull-up, so they and the fault limits must change for this board.
- The endstop pins are input-only, because they pass through a buffer and a filter. The RGB pin is output-only, at 5 V.
- An HX711 powered from 5 V would put 5 V on a 3.3 V pin. Power it from 3.3 V or shift the level.
- The manual gives no current limit for the heater outputs. The input fuse is 20 A. It advises a cooling fan above 0.8 A
  of motor current.
- Undated shop listings showed about $36 to $56. Current stock was not confirmed.

## Things to know

- Some reference values were written from memory and should be checked against the datasheets: the thermistor table and
  the TMC2209 bytes in the tests, and the HX711 timing in its simulator.
- The emulator, rp2040js, re-fires its watchdog alarm forever once it expires. `chip.mjs` treats that moment as a chip
  reset. It also logs every event by default, which is slow, so `chip.mjs` silences it.
- The code has had no separate review.
- The repository has no licence yet. That choice is still open.

## The plan from here

1. Finish the three remaining research tracks and run the fact-check.
2. Choose a design and write down why, with the numbers.
3. Simulate the rest of the machine: pumps, powder, scale and whisk.
4. Write the brewing sequence and the safety supervisor, then the Pico layer.
5. Test simulated brews, normal variation and failures such as a stuck heater, an empty tank or a missing bowl.
6. Make the 3D model, parts list and wiring. Claude's 3D Builds artifact type was the candidate, as it exports STEP and STL.
7. Write a bench-test plan for a real build, and a README that separates what was simulated from what was measured.
