# Offline thermal calibration

Compare the three-temperature simulation with two independently recorded runs on the same isolated test fixture, disconnected from the machine and its controller. This Python 3.9+ standard-library tool only reads CSV files and writes a JSON report to stdout. It neither controls equipment nor changes the simulator.

**There are no physical test results here.** Thermal work remains subject to [bench stage 7 and its prerequisites](../../docs/BENCH.md). Any physical records must come from an independently approved laboratory study. No part of this analysis qualifies a heater, sets a thermal limit or releases hardware.

## Use

Before reviewing any holdout data, freeze the model assumptions, error allocation, fixture revision and run assignments in the private study record. Retain raw records, failed runs, calibrated instrument IDs, measurement uncertainties, time alignment and all processing steps outside Git. The two runs must be independent. Splitting a trace or relabeling a copy invalidates the comparison.

From the repository root, run the synthetic tests with

```sh
python3 -B -m unittest discover -s tools/thermal -v
```

For an existing study, replace both private paths and all three numerical assumptions. The example numbers are illustrative. Neither the 35 J/K model assumption nor the error thresholds are validated.

```sh
python3 -B tools/thermal/fit.py /private/path/fit.csv /private/path/holdout.csv \
  --heater-j-k 35 --uncertainty-c 0.10 --max-error-c 0.40 --series
```

- `--heater-j-k` is the independently established effective heat capacity of the heater in J/K, between 5 and 300. A spreader's capacity must be counted once. Reconsider the model if that assembly needs a separate temperature state.
- `--uncertainty-c` is one conservative positive absolute bound in °C for the measurement contribution to each prediction-minus-observation error. Include reference error, sensor response, timing, initialization, power, mass and fixed-parameter uncertainty propagated to temperature. Derive and review the bound separately. If the bound cannot be justified, the comparison remains exploratory.
- `--max-error-c` is the predeclared per-channel absolute residual budget in °C including that bound. It must exceed the bound and be at most 10 °C. This is a model-comparison criterion, separate from the recipe's stream tolerance.
- `--series` adds signed temperature residuals by timestamp for plotting or checking trends. Omit for a compact report.

## Trace schema

Use this exact header in each UTF-8 CSV. Use decimal numbers without units or thousands separators. Every row needs every field.

```csv
fixture_id,run_id,time_s,power_w,room_c,water_g,heater_c,wall_c,water_c
```

| Column | Required record |
|---|---|
| `fixture_id`, `run_id` | Fixed identifiers within a file, 1–80 ASCII letters, digits, periods, underscores or hyphens, starting with a letter or digit. Same fixture including thermal interfaces, distinct runs. |
| `time_s` | Elapsed seconds from 0, strictly increasing in 0.1–1 s intervals, total duration 20–600 s. Use a common clock and preferably uniform cadence. |
| `power_w` | Independently measured mean electrical power at the heater for the interval **starting at this row**, 0–280 W. Preserve energy under PWM averaging. The final row has no following interval and uses zero. Do not use duty commands or total appliance power. |
| `room_c` | Representative ambient temperature for that interval, 5–40 °C. |
| `water_g` | Independently measured net water mass in grams, repeated unchanged, 50–130 g. Different fills are permitted across runs. Exclude flow, measurable evaporation, partial wetting and phase change. |
| `heater_c`, `wall_c`, `water_c` | Synchronized reference temperatures at the stated instant. The analysis ranges are 0–250, 0–150 and 5–95 °C respectively. These ranges only reject unsupported data. They do not establish safe operating conditions. |

The measured channels must represent the effective element, vessel wall and mixed bulk water states. Preserve separate hot-spot and stratification records. The lagged control probes in [the simulator](../../sim/kettle.h) are unsuitable as direct substitutes. Sensor response must be negligible at this time scale or characterized independently and included in the uncertainty record. The tool does not estimate probe lag, water mixing, local boiling or spatial gradients. If observations contradict those assumptions, reject the model for that application.

Use complete recorded transients including post-power coast. Both records need measurable heating, water rise above twice the uncertainty and at least 5 s of zero input at the end for a numerical screen. The 5 s minimum checks record completeness only. It cannot establish that the physical peak was observed. Verify full afterheat independently. Include a distinct condition such as fill mass in the holdout when the study permits it. Identical numeric records, exact prefixes and reused IDs are rejected. Independence and instrument provenance require manual review.

## What the report means

The first row initializes each run independently. Subsequent temperatures are predicted without resetting to measurements. Each step uses simultaneous transfers and forward Euler intervals of at most 10 ms as in [kettle.cpp](../../sim/kettle.cpp), restricted to the fully covered, constant-mass, single-phase case. The left row supplies power and ambient temperature. Water heat capacity is 4.186 J/g/K. Wall-to-water, wall-to-room and water-to-room conductances are fixed at 12, 0.12 and 0.15 W/K. These uncertain assumptions can bias both estimates.

Only the fit file enters the optimization. The solver minimizes the sum of squared temperature errors over all three channels and all rows after initialization. Each sample has equal weight. Damped Gauss–Newton steps in log space search 0.1–15 W/K for `heater_to_wall_w_k` and 15–400 J/K for `wall_j_k`. The two starting pairs (0.6, 119) and (3.4, 45) span the [narrow-jacket and original model cases](../../docs/RESULTS.md). The lower-error solution is frozen before evaluating the holdout.

- Each channel reports prediction minus measurement as signed mean bias, RMS error, worst absolute error and its timestamp. Observed peaks use sample instants. Predicted peaks include substeps. The first row counts only for initialization and peaks.
- The local sensitivity matrix contains the change in each prediction per change in log conductance or log capacity. Its largest to smallest singular-value ratio is `sensitivity_condition`. A missing finite ratio or one above 100 flags weak separation. `weak_direction_rms_c` equals the smallest singular value times ln(1.2) divided by the square root of the number of scored scalar temperatures. If even that local perturbation along the least visible direction is within the uncertainty bound, treat the pair as unresolved. This heuristic gives no confidence interval or guarantee of uniqueness.
- A fit also stays on hold for nonconvergence, disagreement between starts above 0.02 in either log parameter, estimates within 0.01 log units of a bound, insufficient transients, predicted temperatures above the supported domain or any absolute residual plus uncertainty above budget. Predictions outside the domain have no physical interpretation. Keep flagged estimates out of design decisions.
- Exit 0 means the numerical screen found no flags. Exit 1 means hold and includes a JSON report. Exit 2 identifies invalid inputs on stderr. Do not discard a failed holdout or retune against it. A revised model needs new independent validation.

The tests use simulated 5 ms energy balances, deterministic perturbations, deliberately inconsistent runs and invalid records. They verify arithmetic and data handling. Qualification still requires independent thermal, protection, containment, stream and cup measurements.
