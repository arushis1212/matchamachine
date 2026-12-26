"""Describe Build 04A observations offline. This is not a release test."""
import argparse
import csv
import re
import sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean, stdev

HEADER = (
    "run_id assembly_rev trial instrument_id calibration_ref receiver_id room_C relative_humidity_pct "
    "before_g loaded_g after_transfer_g received_before_g received_after_g bound_g "
    "kettle_set_C seconds_after_ready receiver_C temperature_bound_C result notes"
).split()
MASS, HOT = HEADER[8:14], HEADER[14:18]
TRIALS = {
    "dry": MASS,
    "water60": ["before_g", "loaded_g", "bound_g"],
    "water80": ["before_g", "loaded_g", "bound_g"],
    "cup": ["loaded_g", "bound_g"],
    "cassette_empty": ["loaded_g", "bound_g"],
    "kettle_empty": ["loaded_g", "bound_g"],
    "hot": HOT,
}
TARGETS = {"dry": 2, "water60": 60, "water80": 80}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(row, field):
    value = row[field]
    require(re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,6})?", value), f"invalid or missing {field}")
    return D(value)


def measure(row):
    """Return primary quantity, absolute bound, descriptive details and hold reasons."""
    trial = row["trial"]
    fields = TRIALS[trial]
    for name in MASS + HOT:
        require(name in fields or not row[name], f"unexpected {name} for {trial}")
    v = {name: number(row, name) for name in fields}
    if trial == "hot":
        setting, delay, actual, bound = (v[field] for field in HOT)
        require(40 <= setting <= 100, "setpoint outside B05 range")
        require(actual <= 100 and bound >= D("0.3"), "check receiver_C and B06 temperature bound")
        return actual, bound, f"set={setting} C delay={delay} s difference={actual - setting:+f} C", []

    # The dry boat is on B01. The independent receiver and all other loads are on B02.
    for name in fields[:-1]:
        small = trial == "dry" and name in MASS[:3]
        maximum, division = (120, D("0.001")) if small else (1200, D("0.01"))
        require(0 < v[name] <= maximum and v[name] % division == 0,
                f"{name} must be a positive gross reading up to {maximum} g in {division} g steps")
    bound = v["bound_g"]
    require(bound >= D("0.005"), "bound_g below half a B02 division")
    loaded = v["loaded_g"]
    if trial not in TARGETS:
        comparison = f" offset from 300 g={loaded - 300:+f} g" if trial == "cup" else ""
        return loaded, bound, "gross" + comparison, []

    added, uncertainty = loaded - v["before_g"], 2 * bound
    holds = []
    if trial != "dry":
        if added <= 0:
            holds.append("no positive water gain")
        return added, uncertainty, "net water", holds

    residue = v["after_transfer_g"] - v["before_g"]
    transferred = loaded - v["after_transfer_g"]
    collected = v["received_after_g"] - v["received_before_g"]
    gap = transferred - collected
    if min(added, transferred, collected) <= 0:
        holds.append("nonpositive dry addition, transfer or catch")
    if residue < -uncertainty:
        holds.append("boat lighter than baseline beyond bound")
    if abs(gap) > 4 * bound:
        holds.append("transfer and catch disagree beyond bounds")
    detail = (f"added={added} residue={residue} transferred={transferred} (each ±{uncertainty} g) "
              f"gap={gap} ±{4 * bound} g")
    return collected, uncertainty, detail, holds


def metadata(row, seen, known_roles):
    run, trial, instruments = row["run_id"], row["trial"], row["instrument_id"]
    rev, receiver = row["assembly_rev"], row["receiver_id"]
    require(trial in TRIALS, "unsupported trial")
    require(all(ID.fullmatch(x) for x in (run, rev, receiver)), "missing or invalid run, revision or receiver")
    require(run.lower() not in seen, "duplicate run_id")
    seen.add(run.lower())
    for key in ("instrument_id", "calibration_ref"):
        ids = row[key].split("+")
        require(len(ids) == (2 if trial == "dry" else 1) and all(ID.fullmatch(x) for x in ids),
                f"check {key} count and format")
    devices = instruments.lower().split("+")
    require(len(set(devices)) == len(devices), "dry weighing requires distinct instruments")
    roles = ("B01", "B02") if trial == "dry" else ("B06" if trial == "hot" else "B02",)
    for device, role in zip(devices, roles):
        require(known_roles.setdefault(device, role) == role, "instrument reused for a different role")
    room, rh = number(row, "room_C"), number(row, "relative_humidity_pct")
    require(room < 100 and rh <= 100, "check room_C or relative_humidity_pct")
    require(row["result"] in ("ok", "reject"), "result must be ok or reject")
    return room, rh


def analyze(path):
    groups = defaultdict(list)
    seen, lines, held, known_roles = set(), [], 0, {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        require(next(rows, None) == HEADER, "use the exact measurements.csv header")
        for fields in rows:
            try:
                require(len(fields) == len(HEADER), "wrong column count")
                row = dict(zip(HEADER, fields))
                run, rev, trial, instruments, calibration, receiver = fields[:6]
                room, rh = metadata(row, seen, known_roles)
                if row["result"] == "reject":
                    require(row["notes"].strip(), "record why the trial was rejected")
                    lines.append(f"HOLD {run} {trial} operator rejection, see original notes")
                    held += 1
                    if not any(fields[8:18]):
                        continue
                    measure(row)  # Complete rejected rows must still match the schema.
                    continue

                quantity, bound, detail, reasons = measure(row)
                unit = "C" if trial == "hot" else "g"
                if trial != "hot" and not (10 <= room <= 30 and rh <= 85):
                    reasons.append("outside EJ operating conditions")
                if trial in TARGETS:
                    error = quantity - TARGETS[trial]
                    detail += f" error={error:+f} g |error|+bound={abs(error) + bound} g"
                if reasons:
                    held += 1
                prefix = "HOLD " if reasons else ""
                lines.append(f"{prefix}{run} {trial} {quantity} ±{bound} {unit}  {detail}  room={room} C RH={rh}%")
                lines.extend("  " + reason for reason in reasons)
                if not reasons:
                    key = (rev, trial, instruments, calibration, receiver)
                    if trial == "hot":
                        key += (f"{number(row, 'kettle_set_C').normalize():f}C",
                                f"{number(row, 'seconds_after_ready').normalize():f}s")
                    groups[key].append(quantity)
            except ValueError as exc:
                raise ValueError(f"line {rows.line_num} — {exc}") from exc

    require(seen, "template has no observations")
    lines.append("Repeatability by revision, trial, instruments, calibration and receiver (holds excluded)")
    for key, values in groups.items():
        unit = "C" if key[1] == "hot" else "g"
        sd = f"{stdev(values):.6f}" if len(values) > 1 else "unavailable"
        lines.append(f"{' / '.join(key)}  n={len(values)} mean={mean(values):.6f} "
                     f"range={min(values)}..{max(values)} sample_SD={sd} {unit}")
    lines.append(f"{len(seen)} records, {held} held. Descriptive only. No machine or stage approval.")
    return "\n".join(lines), int(held > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    args = parser.parse_args()
    try:
        report, code = analyze(args.csv_path)
    except (ValueError, OSError, csv.Error) as exc:
        print(f"HOLD — {exc}", file=sys.stderr)
        return 2
    print(report)
    return code


if __name__ == "__main__":
    sys.exit(main())
