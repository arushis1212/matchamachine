"""Offline numeric screening for BENCH stages 2 and 4. No actuator interface."""
import argparse
import csv
import json
import re
import sys
from decimal import Decimal as D
from itertools import product, zip_longest
from pathlib import Path
from statistics import mean, stdev

SCALE = "series_id cell fixture position repeat direction nominal_g hold_s"
DOSE = "series_id lot fill target_rh_pct fixture"
FILES = {
    "scales.csv": (SCALE, "fixture_c cell_c reference_g indicated_g uncertainty_g status"),
    "doses.csv": (DOSE + " attempt", "fixture_c rh_pct delivered_g uncertainty_g tail_g status"),
    "inspection.csv": (DOSE, "fixture_c rh_pct idle_s leak_g uncertainty_g screen shutter vibration carryover"),
}
TEMPS = ("cold", "warm")
CELLS = {
    "cup": (("center", "NW", "NE", "SE", "SW"), (0, 1, 2, 3, 60), 2),
    "cassette": (("center", "drive_connected"), (0, -1, -2, -3), -2),
    "kettle": (("hose_nominal", "hose_displaced"), (0, 20, 60, 80), 80),
}
SMALL, WATER = D("0.03"), D("0.5")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    # Keep fixed-point inputs small enough for exact subtraction and variance comparison.
    require(isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,6}(?:\.[0-9]{1,6})?", value),
            f"expected a fixed-point number, got {value!r}")
    return D(value)


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate plan key")
    return result


def load_plan(path):
    schema = json.loads(Path(__file__).with_name("plan.template.json").read_text(encoding="utf-8"))
    plan = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    require(isinstance(plan, dict) and plan.keys() == schema.keys(), "use every plan field exactly once")
    for key, example in schema.items():
        values = plan[key] if isinstance(example, list) else [plan[key]]
        require(isinstance(values, list) and len(values) >= (2 if key == "lots" else 1),
                f"missing conditions in {key}")
        for item in values:
            require(isinstance(item, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", item),
                    f"invalid or empty {key}")
        require(len({v.casefold() for v in values}) == len(values), f"duplicate {key}")
    devices = [plan[f"{cell}_cell_id"].casefold() for cell in CELLS]
    devices.append(plan["reference_balance_id"].casefold())
    require(len(set(devices)) == len(devices), "reference balance and cells require distinct instrument IDs")
    require(0 < number(plan["balance_readability_g"]) <= D("0.01"), "balance readability must be ≤0.01 g")
    require(0 < number(plan["cell_temp_uncertainty_c"]), "missing temperature uncertainty")
    cold, warm = (number(plan[t + "_fixture_c"]) for t in TEMPS)
    require(cold + 4 < warm, "fixture bands overlap")
    humidity = sorted(map(number, plan["humidity_pct"]))
    require(0 <= humidity[0] and humidity[-1] <= 100 and
            all(b - a > 4 for a, b in zip(humidity, humidity[1:])), "invalid or overlapping RH bands")
    return plan


def scale_keys(plan):
    for cell, (positions, loads, hold) in CELLS.items():
        directions = ("down", "up") if cell == "cassette" else ("up", "down")
        for temp in TEMPS:
            prefix = (plan["series_id"], cell, temp)
            for position, repeat in product(positions, range(1, 4)):
                for direction, targets in zip(directions, (loads, reversed(loads))):
                    for load in targets:
                        yield prefix + (position, repeat, direction, load, 0)
            for load, seconds in product((0, hold), range(0, 301, 60)):
                yield prefix + (positions[0], 1, "hold", load, seconds)


def groups(plan):
    return product([plan["series_id"]], plan["lots"], plan["fills"], plan["humidity_pct"], TEMPS)


def keys(plan, name):
    if name == "scales.csv":
        return scale_keys(plan)
    if name == "doses.csv":
        return (group + (i,) for group in groups(plan) for i in range(1, 21))
    return groups(plan)


def initialize(source, folder):
    plan = load_plan(source)
    folder.mkdir()  # Refuse to overwrite even an empty existing series.
    (folder / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    for name, (fixed, fields) in FILES.items():
        with (folder / name).open("x", newline="", encoding="utf-8") as output:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(fixed.split() + fields.split())
            for key in keys(plan, name):
                writer.writerow(list(key) + [""] * len(fields.split()))


def records(folder, plan, name):
    fixed, fields = FILES[name]
    columns = fixed.split() + fields.split()
    with (folder / name).open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        require(next(rows, None) == columns, f"{name} header differs from template")
        for line, (expected, row) in enumerate(zip_longest(keys(plan, name), rows), 2):
            label = f"{name}:{line}"
            require(expected is not None and row is not None and len(row) == len(columns) and
                    tuple(map(str, expected)) == tuple(row[:len(expected)]),
                    f"{label} missing, extra or reordered trial or changed key")
            data = dict(zip(columns, row))
            try:
                for field in fields.split():
                    if field.endswith(("_c", "_pct", "_s", "_g")):
                        data[field] = number(data[field])
                    else:
                        allowed = ("ok", "fail", "jam") if field == "status" else ("ok", "fail")
                        require(data[field] in allowed, f"missing or invalid {field}")
                require(data["uncertainty_g"] > 0, "positive mass uncertainty required")
                require(abs(data["fixture_c"] - number(plan[data["fixture"] + "_fixture_c"])) <= 2,
                        "fixture temperature outside planned band")
                if name != "scales.csv":
                    rh = data["rh_pct"]
                    require(0 <= rh <= 100 and abs(rh - number(data["target_rh_pct"])) <= 2,
                            "humidity outside planned band")
                    resolution = number(plan["balance_readability_g"])
                    mass = data["delivered_g" if name == "doses.csv" else "leak_g"]
                    require(mass >= 0 and mass % resolution == 0, "invalid independent balance mass")
                    require(data["uncertainty_g"] >= resolution / 2, "uncertainty below half a division")
            except ValueError as error:
                raise ValueError(f"{label} {error}") from error
            data["line"] = label
            yield expected[1:], data


def scale_report(folder, plan):
    report, failures = [], []
    points, zeros = {}, {}
    for key, row in records(folder, plan, "scales.csv"):
        cell, temp, position, repeat, direction, load, seconds = key
        label = row["line"]
        u = row["uncertainty_g"]
        cell_u = number(plan["cell_temp_uncertainty_c"])
        limit = SMALL if cell != "kettle" and abs(load) <= 3 else WATER
        ref = row["reference_g"]
        require((load == 0 and ref == 0) or (load != 0 and abs(ref - load) <= limit),
                f"{label} incorrect reference load")
        indicated = row["indicated_g"]
        if row["status"] != "ok" or not (-10 + cell_u <= row["cell_c"] <= 40 - cell_u):
            failures.append(f"{label} status or cell temperature")
        gross = indicated - ref
        if (not 0 < indicated < 1000 or (cell == "cup" and not 295 <= gross <= 305)
                or (cell == "cassette" and not 50 <= gross <= 800)):
            failures.append(f"{label} gross indication outside installed range")
        # Residuals share a single original zero. Never tare out a changed seating or warm drift.
        if cell not in points:
            points[cell] = {}
            zeros[cell] = gross, u
            report.append(f"{cell} original loaded indication {gross} g")
        zero, zero_u = zeros[cell]
        error = gross - zero
        points[cell][key[1:]] = error, u
        if abs(error) + u + zero_u > limit:
            failures.append(f"{label} guarded error {abs(error) + u + zero_u} > {limit} g")
        if temp == "warm":
            cold, cold_u = points[cell][("cold",) + key[2:]]
            if abs(error - cold) + u + cold_u > limit:
                failures.append(f"{label} warm shift exceeds {limit} g")
        if direction == "hold" and seconds:
            start, start_u = points[cell][key[1:-1] + (0,)]
            if abs(error - start) + u + start_u > limit:
                failures.append(f"{label} five-minute drift exceeds {limit} g")

    for cell, series in points.items():
        _, zero_u = zeros[cell]
        positions, loads, _ = CELLS[cell]
        for temp, load in product(TEMPS, loads):
            values = [(e, u) for (t, _, _, _, g, _), (e, u) in series.items() if t == temp and g == load]
            cycles = [[series[temp, pos, n, d, load, 0][0] for n in range(1, 4)]
                      for pos, d in product(positions, ("up", "down"))]
            hysteresis = max(abs(a - b) for up, down in zip(cycles[::2], cycles[1::2])
                             for a, b in zip(up, down))
            spread = max(stdev(run) for run in cycles)
            report.append(f"{cell} {temp} {load:+d} g  max |error|={max(abs(e) for e, u in values):.5f}"
                          f"  guarded={max(abs(e) + u + zero_u for e, u in values):.5f}"
                          f"  repeat SD={spread:.5f}  hysteresis={hysteresis:.5f} g")
        warm = max(abs(value - series[('cold',) + key[1:]][0])
                   for key, (value, _) in series.items() if key[0] == "warm")
        drift = max(abs(value - series[key[:-1] + (0,)][0])
                    for key, (value, _) in series.items() if key[3] == "hold")
        report.append(f"{cell} max warm shift={warm:.5f}  max hold drift={drift:.5f} g")
    return report, failures


def dose_report(folder, plan):
    report, failures = [], []
    doses = {}
    for key, row in records(folder, plan, "doses.csv"):
        doses.setdefault(key[:-1], []).append(row)
        mass = row["delivered_g"]
        require(0 <= row["tail_g"] <= mass, f"{row['line']} tail outside total delivered mass")
        if row["status"] != "ok" or abs(mass - 2) + row["uncertainty_g"] > D("0.10"):
            failures.append(f"{row['line']} {row['status']} delivered {mass} ± {row['uncertainty_g']} g")

    for group, row in records(folder, plan, "inspection.csv"):
        samples = doses[group]
        masses = [s["delivered_g"] for s in samples]
        label = f"{group[0]} {group[1]} {group[2]}%RH {group[3]}"
        sd = stdev(masses)
        if sd > D("0.05"):
            failures.append(f"{label} sample SD exceeds 0.05 g")
        if row["idle_s"] != 600 or row["leak_g"] + row["uncertainty_g"] > D("0.02"):
            failures.append(f"{row['line']} idle test requires 600 s and guarded leak ≤0.02 g")
        for check in ("screen", "shutter", "vibration", "carryover"):
            if row[check] != "ok":
                failures.append(f"{row['line']} failed {check}")
        guarded = max(abs(s["delivered_g"] - 2) + s["uncertainty_g"] for s in samples)
        report.append(f"{label} n={len(samples)}  mean={mean(masses):.5f}  SD={sd:.5f}"
                      f"  guarded error={guarded:.5f}"
                      f"  range={min(masses)}..{max(masses)}  max tail={max(s['tail_g'] for s in samples)}"
                      f"  leak={row['leak_g']} ± {row['uncertainty_g']} g"
                      f"  jams={sum(s['status'] == 'jam' for s in samples)}")
    return report, failures


def evaluate(folder, include_doses):
    plan = load_plan(folder / "plan.json")
    print(f"Series {plan['series_id']} | Build {plan['build_id']} | Calibration {plan['calibration_record']}")
    print(f"Drawing {plan['drawing_revision']} | Firmware {plan['firmware_commit']} | "
          f"Traces {plan['trace_record']} | Review {plan['review_record']}")
    failures = []
    sections = [("Stage 2 installed scales", scale_report)]
    if include_doses:
        sections.append(("Stage 4 independent doses", dose_report))
    for title, analyze in sections:
        print(f"\n{title}")
        report, errors = analyze(folder, plan)
        print(*report, sep="\n")
        failures.extend(errors)
    if failures:
        print(*failures, sep="\n")
        print(f"HOLD | {len(failures)} failed checks")
        return 1
    print("Numeric checks passed for requested stages only. Physical review and release remain separate.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    init = commands.add_parser("init")
    init.add_argument("plan", type=Path)
    for command in (init, commands.add_parser("scale"), commands.add_parser("all")):
        command.add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "init":
            initialize(args.plan, args.folder)
            print("Blank records created. No observations evaluated.")
            return 0
        return evaluate(args.folder, args.action == "all")
    except (ValueError, OSError, csv.Error, ArithmeticError) as error:
        print(f"HOLD | incomplete or invalid records | {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
