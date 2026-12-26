# Read a Build 04A bench log

Copy [measurements.csv](../../docs/prototype/measurements.csv) outside the repository. Keep the header and column order. Follow the [independent station procedure](../../docs/prototype/BENCH-KIT.md), keeping any hot reference separate from weighing. This offline Python 3.9+ tool reads records only.

```sh
python3 -B tools/bench/check.py /private/path/measurements.csv
python3 -B -m unittest discover -s tools/bench
```

Enter one row per attempt. Use unique `run_id` values, a consistent `assembly_rev`, an instrument ID, a calibration record ID and a `receiver_id` identifying the object or matched container pair. Each ID starts with a letter or digit and uses up to 80 ASCII letters, digits, dots, hyphens or underscores. Record `room_C` and `relative_humidity_pct`. Use plain nonnegative decimals, at most six digits each side of the point. Leave unused fields empty.

| `trial` | What to record |
|---|---|
| `dry` | Enter two distinct device IDs joined by `+` in `instrument_id`, B01 first and B02 second. Join their `calibration_ref` IDs in the same order. B01 boat masses go in `before_g`, `loaded_g`, `after_transfer_g`. Enter independent B02 receiver masses in `received_before_g`, `received_after_g`. |
| `water60`, `water80` | B02 empty and filled cold receiver in `before_g`, `loaded_g`. |
| `cup`, `cassette_empty`, `kettle_empty` | B02 gross assembly mass in `loaded_g` only. Include grips for the cup. |
| `hot` | Identify B06 and its calibration. Record B05 identity in the setup record. Enter `kettle_set_C`, `seconds_after_ready`, `receiver_C` and `temperature_bound_C` (at least 0.3 °C). Leave all weights blank. |

For every mass trial enter **positive gross readings** and `bound_g`, a documented absolute bound per reading. Use the larger bound across instruments and at least half the coarsest division. The supported [B01 and B02 profiles](../../docs/research/scale-parts.md) are 120 g × 0.001 g and 1,200 g × 0.01 g. Other profiles need separate review. Set `result` to `ok` for usable readings or `reject` with a reason in `notes`. For an aborted attempt with no observations leave all measurement fields blank. Preserve partial or out-of-range records even when they block the report.

## Interpret the output

For dry trials the first value is receiver gain. Transferred mass is loaded boat minus post-transfer boat. Gap is transferred mass minus receiver gain. Two readings cost twice the bound and the four-reading gap costs four times. For water the first value is receiver gain. Errors use the 2, 60 or 80 g target. For hot trials the difference compares a receiver spot reading with the setting. It cannot qualify stream temperature.

The report groups comparable readings by setup IDs and trial, additionally separating hot setpoints and delays. Check ambient conditions yourself and split materially different series. Sample SD uses n−1 and requires two usable attempts. A large target error can be a valid observation. Keep all attempts.

Exit 0 means the log was readable with no holds. Exit 1 marks operator rejections, inconsistent transfers, nonpositive gains or out-of-range weighing conditions. Held rows stay visible and are excluded from summaries. Exit 2 blocks the report on empty, incomplete, malformed or unsupported input. No result certifies accuracy, trial completeness or compliance with [formal bench stages](../metrology/README.md).
