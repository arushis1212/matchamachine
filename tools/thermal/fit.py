"""Offline, two-parameter thermal model comparison for independent fixture traces."""
import argparse
import csv
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import sys
from typing import NamedTuple


CHANNELS = ("heater_c", "wall_c", "water_c")
HEADER = ("fixture_id", "run_id", "time_s", "power_w", "room_c", "water_g") + CHANNELS
RANGES = ((0, 600), (0, 280), (5, 40), (50, 130), (0, 250), (0, 150), (5, 95))
# Bounds for the numerical search, in W/K and J/K. These are not safety limits.
BOUNDS = ((0.1, 15.0), (15.0, 400.0))
LOG_BOUNDS = tuple((math.log(low), math.log(high)) for low, high in BOUNDS)


class Sample(NamedTuple):
    time: float
    power: float
    room: float
    mass: float
    heater: float
    wall: float
    water: float


@dataclass(frozen=True)
class Trace:
    fixture: str
    run: str
    samples: tuple


def read_trace(path):
    samples = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if tuple(next(reader, [])) != HEADER:
            raise ValueError(f"{path}: expected {','.join(HEADER)}")
        for row in reader:
            where = f"{path} row {reader.line_num}"
            if len(row) != len(HEADER):
                raise ValueError(f"{where}: wrong column count")
            if not samples:
                fixture, run = row[:2]
                if not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", s) for s in row[:2]):
                    raise ValueError(f"{where}: invalid fixture or run ID")
            if row[:2] != [fixture, run]:
                raise ValueError(f"{where}: IDs changed")
            try:
                sample = Sample(*map(float, row[2:]))
            except ValueError as exc:
                raise ValueError(f"{where}: expected numeric measurements") from exc
            for name, value, (low, high) in zip(HEADER[2:], sample, RANGES):
                if not low <= value <= high:
                    raise ValueError(f"{where}: {name} outside [{low}, {high}]")
            if samples:
                if not 0.1 - 1e-9 <= sample.time - samples[-1].time <= 1 + 1e-9:
                    raise ValueError(f"{where}: interval must be 0.1 to 1 s")
                if sample.mass != samples[0].mass:
                    raise ValueError(f"{where}: requires constant mass")
            elif sample.time != 0:
                raise ValueError(f"{where}: trace must start at time zero")
            samples.append(sample)
    if not samples or samples[-1].time < 20:
        raise ValueError(f"{path}: need at least 20 s")
    if samples[-1].power != 0:
        raise ValueError(f"{path}: final row must have zero power")
    return Trace(fixture, run, tuple(samples))


def predict(samples, heater_capacity, log_parameters):
    """Mirror simultaneous transfers in sim/kettle.cpp, no flow or phase change."""
    conductance, wall_capacity = map(math.exp, log_parameters)
    first = samples[0]
    heater, wall, water = first[-3:]
    water_capacity = 4.186 * first.mass
    values = []
    peaks = [heater, wall, water]
    for left, right in zip(samples, samples[1:]):
        interval = right.time - left.time
        n = math.ceil(interval / 0.01)
        dt = interval / n
        dh, dw, db = dt / heater_capacity, dt / wall_capacity, dt / water_capacity
        for _ in range(n):
            to_wall = conductance * (heater - wall)
            to_water = 12.0 * (wall - water)
            heater += dh * (left.power - to_wall)
            wall += dw * (to_wall - to_water - 0.12 * (wall - left.room))
            water += db * (to_water - 0.15 * (water - left.room))
            if heater > peaks[0]:
                peaks[0] = heater
            if wall > peaks[1]:
                peaks[1] = wall
            if water > peaks[2]:
                peaks[2] = water
        values.extend((heater - right.heater, wall - right.wall, water - right.water))
    return values, peaks


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sensitivity(residual, point, errors):
    columns = []
    for axis in range(2):
        moved = list(point)
        moved[axis] += 1e-4
        columns.append([(a - b) / 1e-4 for a, b in zip(residual(moved), errors)])
    x, y = columns
    return dot(x, x), dot(x, y), dot(y, y), dot(x, errors), dot(y, errors)


def clamp(value, bounds):
    return max(bounds[0], min(bounds[1], value))


def solve(residual, start):
    """Damped Gauss-Newton steps in log space, with bounded trial points."""
    point = tuple(map(math.log, start))
    errors = residual(point)
    score = dot(errors, errors)
    damping = 1e-3
    for _ in range(30):
        a, b, d, gx, gy = sensitivity(residual, point, errors)
        for _ in range(10):
            aa, dd = a + damping * (1 + a), d + damping * (1 + d)
            det = aa * dd - b * b
            step = ((b * gy - dd * gx) / det, (b * gx - aa * gy) / det)
            trial = tuple(clamp(p + s, limits) for p, s, limits in zip(point, step, LOG_BOUNDS))
            if max(abs(x - y) for x, y in zip(point, trial)) < 1e-7:
                return score, point, True
            new_errors = residual(trial)
            new_score = dot(new_errors, new_errors)
            if new_score < score:
                point, score, errors = trial, new_score, new_errors
                damping = max(1e-9, damping / 3)
                break
            damping *= 10
        else:
            break
    return score, point, False


def identify(samples, capacity, uncertainty, flags):
    def residual(point):
        return predict(samples, capacity, point)[0]

    results = sorted(solve(residual, start) for start in ((0.6, 119), (3.4, 45)))
    _, best, converged = results[0]
    if not converged:
        flags.append("fit did not converge")
    if max(abs(x - y) for x, y in zip(best, results[1][1])) > 0.02:
        flags.append("fit is sensitive to starting values")
    for p, (lo, hi), label in zip(best, LOG_BOUNDS, ("conductance", "wall capacity")):
        if min(p - lo, hi - p) < 0.01:
            flags.append(f"{label} near search boundary")

    # Singular values of the temperature sensitivity to fractional parameter changes.
    errors = residual(best)
    a, b, d, _, _ = sensitivity(residual, best, errors)
    largest = (a + d + math.hypot(a - d, 2 * b)) / 2
    smallest = max(0, (a * d - b * b) / largest) if largest else 0
    condition = math.sqrt(largest / smallest) if smallest else None
    weak_signal = math.log(1.2) * math.sqrt(smallest / len(errors))
    if condition is None or condition > 100 or weak_signal <= uncertainty:
        flags.append("unidentifiable or weak parameter combination at declared uncertainty")
    return best, {"sensitivity_condition": condition, "weak_direction_rms_c": weak_signal}


def evaluate(trace, capacity, point, uncertainty, limit, label, flags, series):
    samples = trace.samples
    errors, peaks = predict(samples, capacity, point)
    report = {"run_id": trace.run, "duration_s": samples[-1].time, "water_g": samples[0].mass,
              "samples_scored": len(samples) - 1, "residuals": {}}
    report["input_j"] = sum(s.power * (t.time - s.time) for s, t in zip(samples, samples[1:]))
    if not report["input_j"]:
        flags.append(f"{label}: no measured heating")
    last_input = max((t.time for s, t in zip(samples, samples[1:]) if s.power), default=0)
    report["coast_s"] = samples[-1].time - last_input
    if report["coast_s"] < 5:
        flags.append(f"{label}: less than 5 s of coast")
    if max(s.water for s in samples) - samples[0].water <= 2 * uncertainty:
        flags.append(f"{label}: water rise unresolved")
    for i, name in enumerate(CHANNELS):
        e = errors[i::3]
        worst = max(range(len(e)), key=lambda j: abs(e[j]))
        magnitude = abs(e[worst])
        observed_peak = max(s[4 + i] for s in samples)
        report["residuals"][name] = {
            "bias_c": sum(e) / len(e), "rmse_c": math.sqrt(dot(e, e) / len(e)),
            "max_abs_c": magnitude, "worst_time_s": samples[1 + worst].time,
            "observed_peak_c": observed_peak, "predicted_peak_c": peaks[i],
        }
        if magnitude + uncertainty > limit:
            flags.append(f"{label}: {name} exceeds residual budget including uncertainty")
        if peaks[i] > RANGES[4 + i][1]:
            flags.append(f"{label}: predicted {name} exceeds model domain")
    if series:
        report["series"] = [dict(time_s=s.time, **dict(zip(CHANNELS, errors[3*j:3*j+3])))
                            for j, s in enumerate(samples[1:])]
    return report


def analyze(fit, holdout, heater_j_k, uncertainty_c, max_error_c, series=False):
    if not 5 <= heater_j_k <= 300:
        raise ValueError("heater capacity must be 5 to 300 J/K")
    if not 0 < uncertainty_c < max_error_c <= 10:
        raise ValueError("require 0 < uncertainty < max error <= 10 C")
    if fit.fixture != holdout.fixture:
        raise ValueError("fixture IDs differ")
    count = min(len(fit.samples), len(holdout.samples))
    if fit.run == holdout.run or fit.samples[:count] == holdout.samples[:count]:
        raise ValueError("require separate runs, not a duplicate or a prefix")
    flags = []
    point, diagnostics = identify(fit.samples, heater_j_k, uncertainty_c, flags)
    report = {
        "fixture_id": fit.fixture, "heater_j_k": heater_j_k,
        "uncertainty_c": uncertainty_c, "max_error_c": max_error_c,
        "heater_to_wall_w_k": math.exp(point[0]), "wall_j_k": math.exp(point[1]),
        "diagnostics": diagnostics, "flags": flags,
    }
    for label, trace in (("fit", fit), ("holdout", holdout)):
        report[label] = evaluate(trace, heater_j_k, point, uncertainty_c, max_error_c, label, flags, series)
    report["status"] = "hold" if flags else "numerical screen only"
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fit", type=Path)
    parser.add_argument("holdout", type=Path)
    for option in ("heater-j-k", "uncertainty-c", "max-error-c"):
        parser.add_argument("--" + option, type=float, required=True)
    parser.add_argument("--series", action="store_true", help="include signed residual rows")
    args = parser.parse_args(argv)
    try:
        report = analyze(read_trace(args.fit), read_trace(args.holdout), args.heater_j_k,
                         args.uncertainty_c, args.max_error_c, args.series)
        print(json.dumps(report, allow_nan=False, indent=2))
        return int(bool(report["flags"]))
    except (ValueError, OSError, csv.Error) as exc:
        print(f"invalid thermal study: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
