# Installed scales and independent dose checks

This offline Python 3.9+ tool creates blank records and screens measurements for [BENCH stages 2 and 4](../../docs/BENCH.md). No hardware results are supplied. It has no actuator interface. A passing report covers the requested numerical checks only. Follow the bench stop rules and independent review requirements at each stage.

## Start a series

From the repository root, copy [the blank plan](plan.template.json) to your private trial directory. Keep records, personal details and raw traces outside Git. Use the existing calibration and review record IDs to link the operator, reviewer, instruments, conditions, uncertainty budget and evidence. Preserve the approved plan separately.

Fill in every JSON field. Use quoted strings, including plain decimal numbers. Use identifiers of up to 80 characters beginning with a letter or digit and containing only letters, digits, underscores, periods and hyphens. Assign distinct IDs to the three installed cells and the independent balance. Set its readability to the actual division in grams, at most 0.01. Record positive absolute temperature uncertainty for the cell thermometer in °C.

Declare at least two distinct lot IDs, every intended cassette fill condition and every intended humidity setpoint in percent. The tool covers their full product at both fixture temperatures. The proposed data collection bands are ±2 percentage points RH and ±2 °C fixture temperature. Separate adjacent targets by more than four units to avoid overlap. These are study choices. Agree on safe fixture temperatures, positions, reference masses and inspection criteria before collecting data.

Replace the example private paths below. The destination must be new. The initialization command copies the plan and generates three CSVs with trial identifiers filled and every measurement blank.

```sh
python3 tools/metrology/check.py init /private/path/plan.json /private/path/series
python3 tools/metrology/check.py scale /private/path/series
python3 tools/metrology/check.py all /private/path/series
```

Run `scale` after stage 2. Run `all` after approved stage 4 work. The latter always rechecks stage 2. Output goes to the terminal. Capture both stdout and stderr to retain incomplete-record errors. Exit code 0 means the command succeeded, 1 means failed measurements or inspections, 2 means incomplete or invalid inputs. Both nonzero results mean **hold**. Initialization alone evaluates nothing.

## Recording rules

Keep the generated key fields, headers, order and row counts intact. Enter UTF-8 CSV with decimal points, a leading digit, up to six digits on either side and no units in numeric cells. A blank differs from a measured zero. Record actual fixture temperature on every row. Use `ok`, `fail` or `jam` for status. Record every attempt including any jam. Never replace a failed shot with a later success. If a failure stops a series, retain the partial files and trace. Do not invent remaining observations. Start a new reviewed series after changes.

### Stage 2 raw capture

For the proposed 80 SPS setup, check a full, unedited [Pico logger](../../firmware/pico/README.md) capture with

```sh
python3 tools/metrology/capture.py /private/path/raw.csv
```

Record before reset and include extra time on both sides of the five-minute hold. The screen requires at least 300 seconds of common coverage from all three channels. It rejects unexpected headers, discontinuous per-channel sequence numbers, timer reversal, missing or saturated counts, reported faults and invalid record shapes. It reports first and last timestamps, sample counts, largest gap and average rate. A nonzero exit means hold. No samples are replaced.

The proposed timing screen uses mean rates of 72–88 SPS and individual gaps of 6.25–18.75 ms around the nominal 12.5 ms period. These are project screening choices, not converter specifications. The logger can diagnose slower boards but a 10 SPS trace fails this particular screen. Passing cannot prove that every conversion was captured, the load was stable or gross grams were measured accurately. Document the exact hold interval, calibration and independent uncertainty separately.

### Stage 2 · scales.csv

The **564 observations** cover cold and warmed dummy fixtures, three independent reseatings at every position, both directions and two five-minute holds per cell and temperature. Positions and repeats are proposed sampling choices. Keep the drive unpowered. Preserve each cell's first cold loaded zero through every repeat, warm measurement and hold. Never re-tare between positions. Keep the original warm-up trace and time stamps in the linked trace record.

| Cell | Signed changes, g | Conditions | Hold changes, g |
|---|---|---|---|
| Cup | 0, 1, 2, 3, 60 and back | Center and four marked corners | 0, 2 |
| Cassette | 0, −1, −2, −3 and back | Centered load free of drive force, then coupled to the stationary drive | 0, −2 |
| Kettle | 0, 20, 60, 80 and back | Nominal hose routing and documented displaced routing | 0, 80 |

Take separate readings on both sides of each turnaround. In the hold rows, keep the same load and log at 0, 60, 120, 180, 240 and 300 s. The cassette starts with calibrated removable masses. Enter an actual **negative** reference change when removing mass.

- `reference_g` is the signed independently known change from the installed baseline, zero for zero-change rows. Use actual calibrated values within the corresponding allocation of the nominal step.
- `indicated_g` is the gross cell indication in grams including the fixture. The design expects an unloaded fixture indication of 295–305 g for the cup assembly and 50–800 g for the cassette assembly. The checks use indication less reference change for this comparison. All indications must be above zero and below 1,000 g.
- `cell_c` is the measured cell body temperature. Including its uncertainty, it must stay inside the assumed [TAL221 range](../../docs/research/powder-review.md) of −10 to 40 °C. The supplier limit for actual parts must still be checked.
- `uncertainty_g` is a positive absolute bound for the indicated-minus-reference residual at this point, including measurement resolution and reference uncertainty. Document coverage and assumptions separately. For a comparison, the tool sums both endpoint bounds conservatively. It reserves two bounds even at the first baseline.

The error is indication minus reference change minus the original loaded indication. The tool checks its absolute value plus both bounds against 0.03 g for cup and cassette small changes and 0.5 g for water, including kettle zero. It applies the same rule to matched warm minus cold readings and each hold reading minus the start of that hold. It reports the worst three-reseating sample SD per position and direction and the largest absolute paired up/down difference. Those two diagnostics are descriptive. No per-position calibration or fitted drift is subtracted.

### Stage 4 · doses.csv and inspection.csv

At each declared condition, measure **20 consecutive attempts on an independent balance**. Use `delivered_g` for total mass reaching the receiver including the tail and `tail_g` for the portion arriving after stop. Record actual RH. Do not substitute estimated auger output or either installed indication. A zero or partial delivery after a jam remains a failed attempt.

For each group record one 600 s idle collection in `inspection.csv`. Enter the independently measured `leak_g` and separate `ok` or `fail` results for screen, shutter, vibration and carryover after disassembly. Document the inspection method in the review record. Enter positive uncertainties for the final net delivered and leak masses, including tare and calibration effects. They must be at least half a balance division. Both measured masses must be nonnegative multiples of the declared division.

Every shot must meet |delivered − 2.00| + uncertainty ≤ 0.10 g. Each group's observed sample SD (denominator 19) must be ≤0.05 g. Leak plus uncertainty must be ≤0.02 g. A jam or failed inspection always holds the series. The report shows mean, range, largest guarded error, SD, maximum tail, leakage and jam count by group. The program cannot authenticate the physical measurements, calibration, execution order or absence of unrecorded failures. Review raw records against the approved plan before drawing conclusions.

## Automated checks

```sh
python3 -m unittest discover -s tools/metrology
```

The tests generate synthetic data in temporary directories and remove them after each case. They cover incomplete matrices, scale drift, hysteresis, signed cassette loss, hose load, guard bands, sample SD, idle leakage, jam handling and invalid inputs.
